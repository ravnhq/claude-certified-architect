#!/usr/bin/env python3
"""Build exam_<lang>.html — the unified CCAF practice quiz.

Usage: python3 utils/build_exam_html.py [lang ...]   (lang: en es pt — default: all)

Merges the guide, mock and (English only) imported questions (see exam_data.py)
into one quiz per language with:
  * sidebar grouped by CCAF domain
  * study mode (reveal on answer) vs exam mode (reveal at the end)
  * per-option explanations
  * randomized question order within each domain (persisted, so a refresh keeps
    the same order and answers)
  * two attempt lengths: full (default, mirrors the real exam's size) and a
    quick drill of about a third of the draw, still weighted per domain
  * a domain drill: scope the attempt to one domain to work its whole bank,
    scored raw (no scaled pass/fail verdict)
  * scoring over the full total with a pass threshold and a per-domain breakdown

All tracks share render_page(). Check the generated pages with
`node utils/test_exam_engine.mjs` and `node utils/test_exam_render.mjs`.
"""
import base64, glob, hashlib, json, os, sys
from collections import Counter

UTILS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(UTILS_DIR)
DATA_DIR = os.path.join(ROOT_DIR, "ccaf", "data")
sys.path.insert(0, UTILS_DIR)
import exam_data  # noqa: E402
from blueprint import expected_draw  # noqa: E402

LANG_TITLES = {
    "en": "Claude Certified Architect — Foundations Practice Exam",
    "es": "Claude Certified Architect — Foundations · Examen de práctica",
    "pt": "Claude Certified Architect — Foundations · Exame de prática",
}
LANG_LABELS = {"en": "English", "es": "Español", "pt": "Português"}

# All user-facing UI strings, per language.
UI = {
    "en": {
        "questions": "Questions", "answered": "Answered", "mode_study": "Study",
        "mode_exam": "Exam", "mode_hint_study": "Answers reveal as you go",
        "mode_hint_exam": "Answers reveal at the end",
        "prev": "← Prev", "next": "Next →", "finish": "Finish &amp; Review",
        "finish_confirm": ("{n} question(s) still need an answer. Incomplete answers "
                           "earn no credit. Finish and see your score?"),
        "back_to_answers": "← Back to my answers",
        "study_switch_confirm": ("Switching to Study reveals the correct answer "
                                 "for every question you have already answered. "
                                 "Continue?"),
        "time_label": "Time", "skip_to_question": "Skip to the question",
        "answer_recorded": "Answer recorded.",
        "question": "Question", "your_answer": "Your answer", "correct": "Correct",
        "why": "Why", "complete": "Exam Complete", "answered_of":
        "You answered {a} of {t} questions.", "unanswered":
        "&#9888; {n} question(s) not answered (counted as incorrect).",
        "score": "Practice score", "pass": "PASS", "fail": "FAIL", "by_domain":
        "Score by domain", "review_wrong": "Review incorrect answers",
        "all_correct": "Every question correct — outstanding!",
        "restart": "New attempt — new random draw", "weight": "weight",
        "threshold_note": "Practice target of {p}/1000 across 60 domain-weighted questions.",
        "practice_note": ("We multiply the fraction correct by 1,000. "
                          "Anthropic adjusts for exam difficulty, so 72% here does not predict a passing score."),
        "unscored": "Unscored",
        "unscored_note": ("{n} questions were for practice only. The scores below cover "
                          "the other {s} questions. Review includes misses from both groups."),
        "incorrect": "incorrect", "domain": "Domain",
        "select_n": "Select {n} responses.",
        "select_full": "All {n} responses chosen. Deselect one to change your answer.",
        "not_answered": "Not answered", "incomplete_answer": "incomplete answer",
        "length_full": "Full · {n}", "length_quick": "Quick · {n}",
        "length_aria": "Attempt length",
        "new_set": "New set",
        "focus_all": "All domains",
        "focus_label": "Drill one domain",
        "focus_note": ("Domain {d} drill: all {n} questions from this domain, "
                       "reshuffled every attempt. Switch back to All domains "
                       "for a full exam draw."),
        "drill_score": "Domain {d} score",
        "focus_report": "Score-report focus",
        "report_note": ("Targeted practice covers every domain in {n} questions. "
                        "Lower scores give sections or individual topics more weight."),
        "report_score": "Targeted practice",
        "new_draw_confirm": ("Start a new attempt with a fresh random draw? "
                             "Your current answers will be cleared."),
        "draw_note_full": ("Each attempt draws {n} of {bank} questions by domain weight. "
                           "Allow 120 minutes. The real exam groups questions into four of six scenarios."),
        "draw_note_quick": ("Quick drill: {n} questions drawn at random, "
                            "weighted across domains — a fresh set every "
                            "attempt."),
        "summary_rotate": ("This attempt was one random draw of {n} questions "
                           "from the {bank}-question bank. Start a new attempt "
                           "for a different set — the questions rotate every "
                           "time."),
        "threshold_note_quick": "Quick drill practice target of {p}/1000.",
        "misses_btn": "My misses · {n}",
        "misses_label": "Drill my misses",
        "misses_empty": "No misses yet",
        "misses_note": ("Weak-spot drill: the {n} question(s) you have "
                        "answered wrong before, most-missed first."),
        "misses_score": "Weak-spot score",
        "misses_clear": "Clear my misses",
        "misses_clear_confirm": ("Clear the record of every question you have "
                                 "missed? This also ends the attempt in "
                                 "progress."),
        "bank_link": "Question bank", "exam_link": "Practice exam", "browse_all": "All topics",
        "browse_title": "Question bank",
        "browse_search": "Search questions, options and explanations",
        "browse_domain": "Filter by domain",
        "browse_count": "{n} of {bank} questions",
        "browse_none": "No question matches this filter.",
        "cluster_note": "{i} of {n} variants of this scenario",
        "loading": "Loading questions\u2026",
        "options": "Options", "close": "Close", "jump_to": "Jump to question",
        "topics": "Topics",
        "report_missing": "This drill needs scores for the current exam objectives.",
        "report_upload": "Upload your score report PDF",
        "load_failed": "The question bank could not be loaded. Check your connection and reload the page.",
    },
    "es": {
        "questions": "Preguntas", "answered": "Respondidas", "mode_study": "Estudio",
        "mode_exam": "Examen", "mode_hint_study": "Las respuestas se revelan al instante",
        "mode_hint_exam": "Las respuestas se revelan al final",
        "prev": "← Anterior", "next": "Siguiente →", "finish": "Finalizar y revisar",
        "finish_confirm": ("Quedan {n} pregunta(s) sin responder y contarán como "
                           "incorrectas. ¿Finalizar y ver tu puntuación?"),
        "back_to_answers": "← Volver a mis respuestas",
        "study_switch_confirm": ("Cambiar a Estudio revela la respuesta correcta "
                                 "de cada pregunta que ya respondiste. ¿Continuar?"),
        "time_label": "Tiempo", "skip_to_question": "Ir a la pregunta",
        "answer_recorded": "Respuesta registrada.",
        "question": "Pregunta", "your_answer": "Tu respuesta", "correct": "Correcta",
        "why": "Por qué", "complete": "Examen completado", "answered_of":
        "Respondiste {a} de {t} preguntas.", "unanswered":
        "&#9888; {n} pregunta(s) sin responder (cuentan como incorrectas).",
        "score": "Puntaje de práctica", "pass": "APROBADO", "fail": "REPROBADO", "by_domain":
        "Puntaje por dominio", "review_wrong": "Revisar respuestas incorrectas",
        "all_correct": "¡Todas correctas — excelente!",
        "restart": "Nuevo intento — nuevo sorteo aleatorio", "weight": "peso",
        "threshold_note": "Meta de práctica de {p}/1000 en 60 preguntas según el peso de cada dominio.",
        "practice_note": ("Multiplicamos la proporción de aciertos por 1000. Anthropic ajusta el puntaje "
                          "según la dificultad del examen, así que acertar el 72% aquí no garantiza aprobar."),
        "incorrect": "incorrectas", "domain": "Dominio",
        "select_n": "Selecciona {n} respuestas.",
        "select_full": "Ya elegiste las {n} respuestas. Deselecciona una para cambiar tu respuesta.",
        "not_answered": "Sin responder", "incomplete_answer": "respuesta incompleta",
        "length_full": "Completo · {n}", "length_quick": "Rápido · {n}",
        "length_aria": "Duración del intento",
        "new_set": "Nuevo sorteo",
        "focus_all": "Todos los dominios",
        "focus_label": "Practicar un dominio",
        "focus_note": ("Práctica del dominio {d}: las {n} preguntas de este "
                       "dominio, reordenadas en cada intento. Vuelve a Todos "
                       "los dominios para un sorteo completo."),
        "drill_score": "Puntaje del dominio {d}",
        "focus_report": "Enfoque del informe de resultados",
        "report_note": ("Las {n} preguntas cubren los cinco dominios y dan más peso "
                        "a las secciones o temas con menor puntaje."),
        "report_score": "Práctica dirigida",
        "new_draw_confirm": ("¿Iniciar un nuevo intento con un nuevo sorteo "
                             "aleatorio? Tus respuestas actuales se borrarán."),
        "draw_note_full": ("Cada intento sortea {n} de {bank} preguntas según el peso de cada dominio. "
                           "Reserva 120 minutos. El examen real agrupa las preguntas en cuatro de seis escenarios."),
        "draw_note_quick": ("Práctica rápida: {n} preguntas sorteadas al azar, "
                            "ponderadas entre dominios — un conjunto nuevo en "
                            "cada intento."),
        "summary_rotate": ("Este intento fue un sorteo aleatorio de {n} "
                           "preguntas de un banco de {bank}. Inicia un nuevo "
                           "intento para recibir un conjunto distinto: las "
                           "preguntas rotan cada vez."),
        "threshold_note_quick": "Meta de práctica rápida de {p}/1000.",
        "misses_btn": "Mis fallos · {n}",
        "misses_label": "Practicar mis fallos",
        "misses_empty": "Sin fallos aún",
        "misses_note": ("Práctica de puntos débiles: las {n} pregunta(s) que "
                        "ya respondiste mal, empezando por las más falladas."),
        "misses_score": "Puntaje de puntos débiles",
        "misses_clear": "Borrar mis fallos",
        "misses_clear_confirm": ("¿Borrar el registro de todas las preguntas "
                                 "que fallaste? También termina el intento en "
                                 "curso."),
        "bank_link": "Banco de preguntas", "exam_link": "Examen de práctica", "browse_all": "Todos los temas",
        "browse_title": "Banco de preguntas",
        "browse_search": "Buscar en preguntas, opciones y explicaciones",
        "browse_domain": "Filtrar por dominio",
        "browse_count": "{n} de {bank} preguntas",
        "browse_none": "Ninguna pregunta coincide con este filtro.",
        "cluster_note": "{i} de {n} variantes de este escenario",
        "loading": "Cargando preguntas\u2026",
        "options": "Opciones", "close": "Cerrar", "jump_to": "Ir a la pregunta",
        "topics": "Temas",
        "report_missing": "Esta práctica requiere resultados de los objetivos actuales del examen.",
        "report_upload": "Subir el informe de resultados en PDF",
        "load_failed": "No se pudo cargar el banco de preguntas. Revisa tu conexi\u00f3n y recarga la p\u00e1gina.",
    },
    "pt": {
        "questions": "Perguntas", "answered": "Respondidas", "mode_study": "Estudo",
        "mode_exam": "Exame", "mode_hint_study": "As respostas aparecem na hora",
        "mode_hint_exam": "As respostas aparecem no final",
        "prev": "← Anterior", "next": "Próxima →", "finish": "Finalizar e revisar",
        "finish_confirm": ("Restam {n} pergunta(s) sem resposta, que contarão como "
                           "incorretas. Finalizar e ver sua pontuação?"),
        "back_to_answers": "← Voltar às minhas respostas",
        "study_switch_confirm": ("Mudar para Estudo revela a resposta correta de "
                                 "cada pergunta que você já respondeu. Continuar?"),
        "time_label": "Tempo", "skip_to_question": "Ir para a pergunta",
        "answer_recorded": "Resposta registrada.",
        "question": "Pergunta", "your_answer": "Sua resposta", "correct": "Correta",
        "why": "Por que", "complete": "Exame concluído", "answered_of":
        "Você respondeu {a} de {t} perguntas.", "unanswered":
        "&#9888; {n} pergunta(s) sem resposta (contam como incorretas).",
        "score": "Pontuação de treino", "pass": "APROVADO", "fail": "REPROVADO", "by_domain":
        "Pontuação por domínio", "review_wrong": "Revisar respostas incorretas",
        "all_correct": "Todas corretas — excelente!",
        "restart": "Nova tentativa — novo sorteio aleatório", "weight": "peso",
        "threshold_note": "Meta de treino de {p}/1000 em 60 perguntas distribuídas pelo peso de cada domínio.",
        "practice_note": ("Multiplicamos a proporção de acertos por 1000. A Anthropic ajusta a pontuação "
                          "pela dificuldade do exame, então acertar 72% aqui não garante a aprovação."),
        "incorrect": "incorretas", "domain": "Domínio",
        "select_n": "Selecione {n} respostas.",
        "select_full": "As {n} respostas já foram escolhidas. Desmarque uma para alterar sua resposta.",
        "not_answered": "Sem resposta", "incomplete_answer": "resposta incompleta",
        "length_full": "Completo · {n}", "length_quick": "Rápido · {n}",
        "length_aria": "Duração da tentativa",
        "new_set": "Novo sorteio",
        "focus_all": "Todos os domínios",
        "focus_label": "Treinar um domínio",
        "focus_note": ("Treino do domínio {d}: as {n} perguntas deste domínio, "
                       "reordenadas a cada tentativa. Volte a Todos os domínios "
                       "para um sorteio completo."),
        "drill_score": "Pontuação do domínio {d}",
        "focus_report": "Foco no relatório de resultados",
        "report_note": ("As {n} perguntas cobrem os cinco domínios e dão mais peso "
                        "às seções ou aos temas com menor pontuação."),
        "report_score": "Prática direcionada",
        "new_draw_confirm": ("Iniciar uma nova tentativa com um novo sorteio "
                             "aleatório? Suas respostas atuais serão "
                             "apagadas."),
        "draw_note_full": ("Cada tentativa sorteia {n} de {bank} perguntas conforme o peso de cada domínio. "
                           "Reserve 120 minutos. O exame real agrupa as perguntas em quatro de seis cenários."),
        "draw_note_quick": ("Treino rápido: {n} perguntas sorteadas ao acaso, "
                            "ponderadas entre os domínios — um conjunto novo "
                            "a cada tentativa."),
        "summary_rotate": ("Esta tentativa foi um sorteio aleatório de {n} "
                           "perguntas de um banco de {bank}. Inicie uma nova "
                           "tentativa para receber um conjunto diferente: as "
                           "perguntas mudam a cada vez."),
        "threshold_note_quick": "Meta de treino rápido de {p}/1000.",
        "misses_btn": "Meus erros · {n}",
        "misses_label": "Treinar meus erros",
        "misses_empty": "Sem erros ainda",
        "misses_note": ("Treino de pontos fracos: as {n} pergunta(s) que você "
                        "já errou, começando pelas mais erradas."),
        "misses_score": "Pontuação dos pontos fracos",
        "misses_clear": "Limpar meus erros",
        "misses_clear_confirm": ("Limpar o registro de todas as perguntas que "
                                 "você errou? Isso também encerra a tentativa "
                                 "em curso."),
        "bank_link": "Banco de questões", "exam_link": "Exame de prática", "browse_all": "Todos os temas",
        "browse_title": "Banco de questões",
        "browse_search": "Buscar em perguntas, opções e explicações",
        "browse_domain": "Filtrar por domínio",
        "browse_count": "{n} de {bank} perguntas",
        "browse_none": "Nenhuma pergunta corresponde a este filtro.",
        "cluster_note": "{i} de {n} variantes deste cenário",
        "loading": "Carregando quest\u00f5es\u2026",
        "options": "Op\u00e7\u00f5es", "close": "Fechar", "jump_to": "Ir para a pergunta",
        "topics": "Temas",
        "report_missing": "Este treino precisa de resultados para os objetivos atuais do exame.",
        "report_upload": "Enviar o relatório de resultados em PDF",
        "load_failed": "N\u00e3o foi poss\u00edvel carregar o banco de quest\u00f5es. Verifique sua conex\u00e3o e recarregue a p\u00e1gina.",
    },
}

_FAVICON_PATH = os.path.join(ROOT_DIR, "docs", "assets", "favicon.png")
try:
    _FAVICON_DATA_URI = "data:image/png;base64," + base64.b64encode(
        open(_FAVICON_PATH, "rb").read()).decode()
except FileNotFoundError:
    _FAVICON_DATA_URI = ""

# Official RAVN wordmark — inlined so fill:currentColor follows the brand bar color.
RAVN_LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 148 33" '
    'aria-label="Ravn" role="img" height="20" fill="currentColor">'
    '<path d="M147.001 0.000976562H139.097V21.1196L120.763 0.00198534H112.859V32.9979H120.763V11.8853L139.095 33.001L139.098 32.9979H147.001V0.000976562Z"/>'
    '<path d="M94.3156 33H85.8811L73.0273 0H81.4608L90.0978 22.1056L98.7348 0H107.169L94.3156 33Z"/>'
    '<path d="M64.4406 0H56.0061L43.1523 33H51.5868L60.2238 10.8934L68.8598 33H77.2943L64.4406 0Z"/>'
    '<path d="M28.8517 22.5101C33.8779 21.1825 37.5735 16.7376 37.5735 11.4583C37.5735 5.23989 32.4481 0.178564 26.0589 0.00605301V0H7.64995H0L6.34956 7.63688H7.64995V7.6389H25.7781C27.9333 7.66916 29.671 9.36703 29.671 11.4573C29.671 13.5668 27.902 15.2768 25.7197 15.2768H22.8382H12.7002L27.4355 33H37.5724L28.8517 22.5101Z"/>'
    '<path d="M8.53644 32.9974C11.4172 32.9974 13.7526 30.7402 13.7526 27.9557C13.7526 25.1713 11.4172 22.9141 8.53644 22.9141C5.65565 22.9141 3.32031 25.1713 3.32031 27.9557C3.32031 30.7402 5.65565 32.9974 8.53644 32.9974Z"/></svg>'
)

SLIDERS_SVG = (
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" aria-hidden="true">'
    '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12"/>'
    '<circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/></svg>'
)

CSS = """
/* Study controls use the current Ravn palette; feedback colors remain semantic. */
:root {
  --bg: #0E0E0E; --surface: #141414; --surface-2: #1C1C1C;
  --fg: #FFFFFF; --fg-soft: #D4D4D4; --muted: #A3A3A3; --subtle: #949494;
  --border: #292929; --border-strong: #333333;
  --accent: #F8E3A0; --accent-soft: rgba(248,227,160,0.12); --accent-fg: #0E0E0E;
  --bad: #C16B57; --bad-soft: rgba(193,107,87,0.14);
  --good: #6FA97C; --good-soft: rgba(111,169,124,0.14); --good-fg: #0E0E0E;
  --r-sm: 4px; --r-md: 8px;
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body { height: 100%; }
body { font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 16px; line-height: 1.6; background: var(--bg); color: var(--fg);
  height: 100vh; height: 100dvh; overflow: hidden; display: flex; flex-direction: column;
  -webkit-font-smoothing: antialiased; }

.ravn-topbar { position: sticky; top: 0; z-index: 20; display: flex; align-items: center;
  justify-content: space-between; padding: 12px 32px; background: var(--bg); color: var(--fg);
  border-bottom: 1px solid var(--border); flex-shrink: 0; }
.ravn-brand { display: inline-flex; align-items: center; gap: 16px; color: var(--fg);
  text-decoration: none; font-weight: 600; }
.ravn-brand:hover { color: var(--accent); }
.ravn-brand svg { height: 20px; width: auto; fill: currentColor; flex-shrink: 0; }
.ravn-brand-tagline { font-size: 12px; color: var(--muted); text-transform: uppercase;
  letter-spacing: 0.167em; font-weight: 600; }

/* Mode toggle in the brand bar */
.mode-toggle { display: inline-flex; align-items: center; gap: 0; background: transparent;
  border: 1px solid var(--border-strong); border-radius: var(--r-md); overflow: hidden; }
.mode-toggle button { background: none; border: none; color: var(--muted); cursor: pointer;
  font-family: inherit; font-size: 11.5px; font-weight: 600; text-transform: uppercase;
  letter-spacing: 0.1em; padding: 6px 14px; transition: background .15s, color .15s; }
.mode-toggle button.active { background: var(--accent); color: var(--accent-fg); }
.mode-hint { font-size: 11.5px; color: var(--subtle); margin-left: 12px; }
.mode-controls { display: flex; align-items: center; flex-wrap: wrap; gap: 6px 0;
  min-width: 0; justify-content: flex-end; }
.mode-toggle, .new-draw-btn, .misses-btn, .browse-btn { flex-shrink: 0; }
.length-toggle { margin-left: 10px; }
.mode-toggle button:disabled { opacity: .35; cursor: default; }
.focus-select { margin-left: 10px; background: var(--surface); color: var(--fg);
  border: 1px solid var(--border-strong); border-radius: var(--r-md);
  font-family: inherit; font-size: 11.5px; font-weight: 600;
  text-transform: uppercase; letter-spacing: .08em; padding: 6px 8px;
  /* A select sizes to its longest option, and the domain names are long
     enough to push the rest of the header off the row. */
  max-width: 220px; min-width: 0; cursor: pointer; }
.focus-select:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.focus-select:disabled { opacity: .35; cursor: default; }
.new-draw-btn { margin-left: 10px; }
.new-draw-btn .dn-icon { margin-right: 5px; }

/* Rotation notice — the strip under the brand bar and the summary callout both
   say the same thing: every attempt is a fresh random draw from the bank. */
.draw-note { padding: 8px 32px; background: var(--surface); color: var(--muted);
  font-size: 12.5px; line-height: 1.5; border-bottom: 1px solid var(--border);
  flex-shrink: 0; }
.dn-icon { color: var(--accent); font-weight: 700; margin-right: 7px; }
.rotate-note { margin-top: 26px; padding: 14px 18px; background: var(--accent-soft);
  border: 1px solid var(--accent); border-radius: var(--r-md); font-size: 13.5px;
  color: var(--fg-soft); line-height: 1.6; }

.shell { display: flex; flex: 1; min-height: 0; overflow: hidden; }
.shell.bank .main { flex: 1 1 auto; }
/* Bank table of contents: one row per group, its subdomains beneath, counts on
   the right. Mirrors the exam sidebar so the two pages feel like one tool. */
.toc-group { display: flex; align-items: center; width: 100%; padding: 12px 16px 5px;
  background: none; border: none; color: var(--muted); cursor: pointer; text-align: left;
  font-family: inherit; font-size: 10.5px; font-weight: 700; letter-spacing: .12em;
  text-transform: uppercase; }
.toc-group:hover, .toc-group.active { color: var(--accent); }
.toc-sub { display: flex; align-items: baseline; gap: 8px; width: 100%; padding: 5px 16px 5px 18px;
  color: var(--muted); text-decoration: none; font-size: 12.5px; line-height: 1.4;
  border-left: 2px solid transparent; }
.toc-sub.active { background: var(--accent-soft); color: var(--accent); border-left-color: var(--accent); }
.toc-sub .toc-id { flex: 0 0 auto; font-family: "JetBrains Mono", ui-monospace, Menlo, monospace;
  font-size: 11px; font-weight: 600; color: var(--accent); }
.toc-sub .toc-n { margin-left: auto; flex: 0 0 auto; font-size: 11px; color: var(--subtle); }
.br-sub .br-anchor { margin-left: auto; color: var(--subtle); text-decoration: none;
  font-weight: 400; opacity: 0; }
.br-sub:hover .br-anchor, .br-sub:target .br-anchor { opacity: 1; }
.br-sub .br-anchor:hover { color: var(--accent); }
.br-sub:target { color: var(--accent); }

.sidebar { width: 272px; min-width: 272px; background: var(--surface); color: var(--muted);
  display: flex; flex-direction: column; overflow: hidden; min-height: 0;
  border-right: 1px solid var(--border); }
.sidebar-header { margin: 0; padding: 18px 16px 12px; font-size: 11.5px; font-weight: 600;
  letter-spacing: .167em; text-transform: uppercase; color: var(--accent);
  border-bottom: 1px solid var(--border); flex-shrink: 0; }
.sidebar-progress { padding: 10px 16px; font-size: 12px; color: var(--muted);
  border-bottom: 1px solid var(--border); flex-shrink: 0; }
.sidebar-progress span { color: var(--fg); font-weight: 600; }
.sidebar-scroll { overflow-y: auto; flex: 1; padding: 8px 0; }
.sidebar-scroll::-webkit-scrollbar { width: 4px; }
.sidebar-scroll::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 2px; }

.domain-group { margin-bottom: 6px; }
.domain-label { padding: 8px 16px 5px; font-size: 11px; font-weight: 600;
  letter-spacing: .14em; text-transform: uppercase; color: var(--muted);
  display: flex; justify-content: space-between; gap: 8px; }
.domain-label .dl-weight { color: var(--subtle); font-weight: 600; }
.q-btn { display: flex; align-items: center; gap: 8px; width: 100%; padding: 6px 16px;
  background: none; border: none; cursor: pointer; font-size: 13.5px; color: var(--muted);
  font-family: inherit; text-align: left; transition: background .15s, color .15s;
  border-left: 3px solid transparent; }
.q-btn.active { background: var(--accent-soft); color: var(--accent); border-left-color: var(--accent); }
.q-btn.answered .q-dot { background: var(--accent); }
.q-btn.answered-correct { color: var(--good); }
.q-btn.answered-correct .q-dot { background: var(--good); }
.q-btn.answered-wrong { color: var(--bad); }
.q-btn.answered-wrong .q-dot { background: var(--bad); }
.q-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--subtle);
  flex-shrink: 0; transition: background .2s; }

.main { flex: 1; display: flex; flex-direction: column; overflow: hidden; min-height: 0; min-width: 0; }
.topbar { background: var(--bg); border-bottom: 1px solid var(--border); padding: 12px 32px;
  display: flex; align-items: center; justify-content: space-between; flex-shrink: 0; }
.topbar-title { margin: 0; font-size: 15px; font-weight: 600; color: var(--fg); }
.visually-hidden { position: absolute; width: 1px; height: 1px; margin: -1px;
  padding: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
.topbar-nav { display: flex; gap: 10px; align-items: center; }
.nav-btn { padding: 8px 18px; border-radius: var(--r-md); border: 1px solid var(--border-strong);
  background: transparent; font-family: inherit; font-size: 12px; cursor: pointer; color: var(--muted);
  font-weight: 600; text-transform: uppercase; letter-spacing: .1em; transition: all .15s; }
.nav-btn:disabled { opacity: .35; cursor: default; }
/* The white fill marks the action the candidate takes 59 times, not the one
   that ends the attempt. Finish inherits the ghost treatment until Next runs
   out, at which point primary moves to it. */
.nav-btn.primary { background: var(--fg); color: var(--bg); border-color: var(--fg); font-weight: 600; }
.nav-btn:focus-visible, .mode-toggle button:focus-visible, .q-btn:focus-visible,
.focus-select:focus-visible, .restart-btn:focus-visible, .new-draw-btn:focus-visible,
.summary-back:focus-visible, .skip-link:focus-visible {
  outline: 2px solid var(--accent); outline-offset: 2px;
}
/* Touch pointers get the full target; a mouse keeps the denser layout. */
@media (pointer: coarse) {
  .nav-btn, .mode-toggle button, .q-btn, .focus-select, .restart-btn,
  .new-draw-btn, .summary-back { min-height: 44px; }
  .q-btn { min-width: 44px; }
}
.skip-link {
  position: absolute; left: -9999px; top: 0; z-index: 100;
  padding: 10px 16px; background: var(--fg); color: var(--bg);
  border-radius: var(--r-md); font-weight: 600;
}
.skip-link:focus { left: 8px; top: 8px; }
.summary-back {
  display: inline-flex; align-items: center; padding: 8px 16px; margin-bottom: 18px;
  border-radius: var(--r-md); border: 1px solid var(--border-strong);
  background: transparent; color: var(--fg); cursor: pointer; font-size: 14px;
}
.summary-back:hover { border-color: var(--accent); color: var(--accent); }
.exam-timer {
  font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 13px;
  color: var(--muted); font-variant-numeric: tabular-nums; letter-spacing: .04em;
}
.exam-timer.over { color: var(--bad); }
.q-counter { font-size: 13px; color: var(--muted); font-weight: 500; }

.content { flex: 1; overflow-y: auto; padding: 36px 48px; }
/* Question text carries paths, env-var names and error codes that have no
   break opportunity of their own; `anywhere` lets them wrap so a long token
   never widens the page past the viewport on a phone. Scoped to the prose
   containers: on a flex row it would also let short labels such as a count
   ("19") shrink to one character per line. */
.q-situation, .q-prompt, .q-select-hint, .opt-text, .opt-expl, .explanation,
.wi-q, .ds-name, .rotate-note, .br-stem, .br-opt-text, .br-opt-expl { overflow-wrap: anywhere; }
.content::-webkit-scrollbar { width: 6px; }
.content::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 3px; }

.q-card { max-width: 820px; margin: 0 auto; }
.q-domain { display: inline-block; background: transparent; color: var(--fg); font-size: 11px;
  font-weight: 600; letter-spacing: .12em; text-transform: uppercase; padding: 4px 11px;
  border: 1px solid var(--border-strong); border-radius: var(--r-sm); margin-bottom: 8px; }
.q-scenario { display: inline-block; background: transparent; color: var(--accent); font-size: 11px;
  font-weight: 600; letter-spacing: .12em; text-transform: uppercase; padding: 4px 11px;
  border: 1px solid var(--accent); border-radius: var(--r-sm); margin-bottom: 16px; margin-left: 8px; }
.q-number { font-size: 11px; color: var(--subtle); margin-bottom: 6px; font-weight: 600;
  letter-spacing: .12em; text-transform: uppercase; }
.q-situation { font-size: 16.5px; color: var(--fg-soft); font-weight: 400; line-height: 1.7;
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--r-md);
  padding: 16px 20px; margin-bottom: 22px; }
.q-situation code, .opt-text code, .explanation code, .opt-expl code {
  background: var(--surface-2); padding: 1px 5px; border-radius: var(--r-sm);
  font-family: "JetBrains Mono", ui-monospace, Menlo, Monaco, monospace; font-size: 13.5px; color: var(--accent); }
.q-prompt { font-size: 17px; font-weight: 700; color: var(--fg); margin-bottom: 20px; }

.q-select { display: inline-block; background: var(--accent-soft); color: var(--accent); font-size: 11.5px;
  font-weight: 700; letter-spacing: .08em; text-transform: uppercase; padding: 5px 12px;
  border-radius: var(--r-sm); margin-bottom: 16px; }
.q-select-hint { font-size: 12.5px; color: var(--subtle); margin: -8px 0 16px; }
.options { display: flex; flex-direction: column; gap: 10px; margin-bottom: 24px; }
.option { border: 1px solid var(--border-strong); border-radius: var(--r-md); background: var(--surface);
  transition: border-color .15s, background .15s; overflow: hidden; }
.option-head { display: flex; align-items: flex-start; gap: 14px; width: 100%; padding: 14px 18px;
  border: 0; background: transparent; color: inherit; font: inherit; text-align: left; cursor: pointer; }
.option-head:focus-visible { outline: 2px solid var(--accent); outline-offset: -3px; }
.option.locked .option-head, .option-head[aria-disabled="true"] { cursor: default; }
.option.locked .option-head:disabled { opacity: 1; }
.option.selected { border-color: var(--accent); }
.opt-letter { width: 30px; height: 30px; min-width: 30px; border-radius: 50%; background: var(--surface-2);
  display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 14px;
  color: var(--muted); transition: background .2s, color .2s; flex-shrink: 0; }
.option.selected .opt-letter { background: var(--accent); color: var(--accent-fg); }
.opt-text { font-size: 15px; color: var(--fg-soft); line-height: 1.55; padding-top: 3px; }
.option.correct { border-color: var(--good); background: var(--good-soft); }
.option.correct .opt-letter { background: var(--good); color: var(--good-fg); }
.option.wrong { border-color: var(--bad); background: var(--bad-soft); }
.option.wrong .opt-letter { background: var(--bad); color: #fff; }
.option.dimmed { opacity: .5; }
.opt-expl { display: none; font-size: 13.5px; line-height: 1.6; color: var(--muted);
  padding: 0 18px 14px 62px; }
.option.locked .opt-expl.show { display: block; }
.option.correct .opt-expl { color: var(--good); }
.option.wrong .opt-expl { color: var(--bad); }

.explanation { margin-top: 4px; padding: 14px 18px; background: var(--surface);
  border-left: 3px solid var(--accent); border-radius: 0 var(--r-md) var(--r-md) 0; font-size: 14.5px;
  color: var(--muted); line-height: 1.65; display: none; }
.explanation.show { display: block; }
.explanation strong { color: var(--accent); }

.summary { max-width: 860px; margin: 0 auto; display: none; }
.summary.show { display: block; }
.summary h1 { font-size: 26px; font-weight: 600; color: var(--fg); margin-bottom: 6px; }
.summary-subtitle { color: var(--muted); font-size: 15px; margin-bottom: 22px; }
.verdict { display: inline-block; font-size: 13px; font-weight: 700; letter-spacing: .12em;
  text-transform: uppercase; padding: 7px 18px; border-radius: var(--r-sm); margin-bottom: 22px; }
.verdict.pass { background: var(--accent-soft); color: var(--accent); border: 1px solid var(--accent); }
.verdict.fail { background: var(--bad-soft); color: var(--bad); border: 1px solid var(--bad); }
.score-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 16px; margin-bottom: 14px; }
.score-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--r-md);
  padding: 20px; text-align: center; }
.score-card .big { font-size: 38px; font-weight: 600; line-height: 1; margin-bottom: 6px; }
.score-card .label { font-size: 11px; color: var(--muted); font-weight: 600;
  text-transform: uppercase; letter-spacing: .12em; }
.score-card.total .big { color: var(--fg); }
.score-card.correct-c .big { color: var(--good); }
.score-card.wrong-c .big { color: var(--bad); }
.threshold-note { font-size: 12.5px; color: var(--subtle); margin-bottom: 26px; }

.domain-scores { background: var(--surface); border: 1px solid var(--border); border-radius: var(--r-md);
  padding: 8px 20px; margin-bottom: 26px; }
.ds-row { display: flex; align-items: center; gap: 14px; padding: 11px 0; border-bottom: 1px solid var(--border); }
.ds-row:last-child { border-bottom: none; }
.ds-name { flex: 1; font-size: 14px; font-weight: 600; color: var(--fg); }
.ds-name small { color: var(--subtle); font-weight: 500; }
.ds-bar { width: 160px; height: 8px; background: var(--surface-2); border-radius: 999px; overflow: hidden; }
.ds-bar > div { height: 100%; background: var(--accent); }
.ds-bar > div.low { background: var(--muted); }
.ds-bar > div.bad { background: var(--bad); }
.ds-pct { width: 92px; text-align: right; font-size: 13px; color: var(--muted); font-weight: 600; }

.section-title { font-size: 18px; font-weight: 700; color: var(--fg); margin-bottom: 12px;
  padding-bottom: 6px; border-bottom: 1px solid var(--border); }
.group-block { background: var(--surface); border: 1px solid var(--border); border-radius: var(--r-md);
  padding: 18px 20px; margin-bottom: 16px; }
.group-title { font-size: 15px; font-weight: 700; color: var(--fg); margin-bottom: 12px;
  display: flex; align-items: center; gap: 10px; }
.group-badge { font-size: 11px; padding: 3px 10px; border-radius: var(--r-sm); font-weight: 600;
  letter-spacing: .1em; text-transform: uppercase; background: var(--bad-soft); color: var(--bad); }
.wrong-item { display: flex; gap: 10px; align-items: flex-start; padding: 12px 0;
  border-bottom: 1px solid var(--border); font-size: 14px; color: var(--muted); }
.wrong-item:last-child { border-bottom: none; }
.wrong-item .wi-n { min-width: 36px; font-weight: 700; color: var(--subtle); font-size: 12px; padding-top: 2px; }
.wrong-item .wi-q { flex: 1; min-width: 0; }
.wrong-item .wi-situation { font-size: 13.5px; color: var(--fg-soft); font-weight: 500; margin-bottom: 4px; line-height: 1.5; }
.wrong-item .wi-prompt { font-size: 13px; color: var(--muted); font-style: italic; margin-bottom: 4px; }
.wrong-item .wi-ans { font-size: 12.5px; margin-top: 3px; color: var(--muted); }
.wi-wrong-tag { color: var(--bad); font-weight: 700; }
.wi-correct-tag { color: var(--good); font-weight: 700; }
.wi-expl { font-size: 12.5px; color: var(--muted); background: var(--surface-2); border-radius: var(--r-sm);
  padding: 8px 10px; margin-top: 6px; line-height: 1.55; }

.restart-btn { margin-top: 28px; padding: 12px 32px; background: var(--fg); color: var(--bg);
  border: none; border-radius: var(--r-md); font-family: inherit; font-size: 12px; font-weight: 600;
  text-transform: uppercase; letter-spacing: .1em; cursor: pointer; transition: background .15s, color .15s; }
.screen { display: none; }
.screen.active { display: block; }

/* Weak-spot drill + browse entry points share the nav-btn shape; `active`
   marks the one currently scoping the page. */
.nav-btn.active { background: var(--accent); color: var(--accent-fg); border-color: var(--accent); }
.dn-action { margin-left: 10px; background: none; border: 0; padding: 0; color: var(--accent);
  font: inherit; font-size: 12.5px; text-decoration: underline; cursor: pointer; }

/* Browse the bank — every question, filtered by domain and free text. Bodies
   are filled on expand, so a 500-item list paints one <summary> row each. */
.browse-head { max-width: 980px; margin: 0 auto 16px; display: flex; flex-wrap: wrap;
  align-items: center; gap: 10px; }
.browse-head h1 { flex: 1 1 100%; font-size: 22px; font-weight: 600; color: var(--fg); }
/* The select carries the exam header's chip metrics, which are two sizes
   smaller than the search box beside it. Both controls state one height here
   so the filter row reads as a single field, not a chip next to an input. */
.browse-head .focus-select { margin-left: 0; height: 36px; padding: 0 10px; }
.browse-search { flex: 1 1 240px; min-width: 0; height: 36px; background: var(--surface); color: var(--fg);
  border: 1px solid var(--border-strong); border-radius: var(--r-md);
  font-family: inherit; font-size: 14px; padding: 0 12px; }
.browse-search:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.browse-count { flex: 0 0 auto; font-size: 12.5px; color: var(--subtle); }
.browse-list, .br-empty { max-width: 980px; margin: 0 auto; }
.br-empty { color: var(--muted); font-size: 14px; }
.br-item { background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--r-md); margin-bottom: 8px; }
.br-item[open] { border-color: var(--border-strong); }
.br-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 10px;
  padding: 12px 16px; cursor: pointer; list-style: none; }
.br-head::-webkit-details-marker { display: none; }
.br-id { flex: 0 0 auto; font-family: "JetBrains Mono", ui-monospace, Menlo, monospace;
  font-size: 11.5px; font-weight: 600; color: var(--accent); }
.br-stem { flex: 1 1 260px; font-size: 14.5px; line-height: 1.5; color: var(--fg-soft); }
.br-ask { display: block; margin-top: 3px; font-size: 12.5px; color: var(--subtle);
  line-height: 1.45; }
/* Rows are grouped by domain, then blueprint subdomain, so a reader scans
   headings instead of tags. Headings stick so the group stays named while its
   rows scroll past. */
.br-group { position: sticky; top: 0; z-index: 1; margin: 22px 0 10px; padding: 6px 0;
  background: var(--bg); font-size: 11px; font-weight: 700; letter-spacing: .12em;
  text-transform: uppercase; color: var(--accent); }
.br-group:first-child { margin-top: 0; }
.br-sub { display: flex; align-items: baseline; gap: 10px; margin: 14px 0 8px; padding: 0 2px;
  font-size: 13.5px; font-weight: 600; color: var(--fg-soft); }
.br-sub .br-id { font-size: 11px; }
.br-sub .br-n { font-size: 12px; font-weight: 500; color: var(--subtle); }
.br-tags { flex: 0 0 auto; display: flex; flex-wrap: wrap; gap: 6px; }
.br-tag { padding: 3px 8px; border: 1px solid var(--border-strong); border-radius: var(--r-sm);
  font-size: 10px; font-weight: 600; letter-spacing: .1em; text-transform: uppercase;
  color: var(--muted); white-space: nowrap; }
.br-tag.cluster { border-color: var(--accent); color: var(--accent);
  font-size: 11px; letter-spacing: normal; text-transform: none; }
.br-tag.src { border-style: dashed; }
.br-body { padding: 0 16px 14px; }
.br-opt { display: flex; gap: 10px; padding: 8px 0; border-top: 1px solid var(--border); }
.br-opt .opt-letter { width: 24px; height: 24px; min-width: 24px; font-size: 12px; }
.br-opt.is-correct .opt-letter { background: var(--good); color: var(--good-fg); }
.br-opt-text { font-size: 14px; line-height: 1.5; color: var(--fg-soft); }
.br-opt.is-correct .br-opt-text { color: var(--fg); font-weight: 600; }
.br-opt-expl { margin-top: 4px; font-size: 12.5px; line-height: 1.55; color: var(--muted); }

/* Hover styles only where a pointer hovers. A touch screen keeps :hover on
   whatever was tapped last, so Next stayed gold and the next question's option
   under the thumb looked selected. */
@media (hover: hover) {
  .nav-btn:not(.active):hover { color: var(--fg); border-color: var(--accent); }
  .nav-btn.primary:hover { background: var(--accent); border-color: var(--accent); color: var(--accent-fg); }
  .option:hover:not(.locked):not(.dimmed) .option-head { background: var(--surface-2); }
  .option:hover:not(.locked):not(.dimmed) { border-color: var(--accent); }
  .q-btn:not(.active):hover { background: var(--surface-2); color: var(--fg); }
  .restart-btn:hover { background: var(--accent); color: var(--accent-fg); }
  .toc-sub:not(.active):hover { background: var(--surface-2); color: var(--fg); }
  .br-head:hover { background: var(--surface-2); }
}

/* Phone-only chrome: the options trigger, the navigator toggle, the sheets'
   close buttons, titles and footers, the bank's Topics button and the answered
   hairline. Desktop shows the same controls in place, so these stay hidden. */
.options-btn, .nav-toggle, .sheet-close, .sheet-title, .sheet-note, .sheet-foot,
.toc-fab, .q-progress, .sheet-backdrop { display: none; }

@media (max-width: 760px) {
  /* Narrow viewports are phones in practice, and pointer:coarse misses a
     touch laptop resized narrow, so the target floor is set here too. */
  .nav-btn, .mode-toggle button, .q-btn, .focus-select, .restart-btn,
  .new-draw-btn, .summary-back, .options-btn, .nav-toggle { min-height: 44px; }
  html, body { height: auto; }
  body { min-height: 100vh; min-height: 100dvh; height: auto; overflow: auto; display: block; }
  body.sheet-open { overflow: hidden; }
  /* No 300ms double-tap wait and no grey flash; :active below is the feedback. */
  button, a, select, summary, input { touch-action: manipulation; -webkit-tap-highlight-color: transparent; }
  .option:not(.locked):not(.dimmed) .option-head:active,
  .q-btn:active, .br-head:active, .toc-sub:active { background: var(--surface-2); }
  .nav-btn:active, .nav-toggle:active { opacity: .7; }
  /* iOS zooms the page into any field set under 16px. */
  .focus-select, .browse-search { font-size: 16px; }

  .ravn-topbar { position: static; flex-wrap: nowrap; gap: 12px;
    padding: calc(10px + env(safe-area-inset-top)) max(16px, env(safe-area-inset-right))
             10px max(16px, env(safe-area-inset-left)); }
  .ravn-brand-tagline { display: none; }
  .options-btn { display: inline-flex; align-items: center; gap: 8px; margin-left: auto;
    padding: 0 14px; background: transparent; color: var(--fg); cursor: pointer;
    border: 1px solid var(--border-strong); border-radius: var(--r-md);
    font-family: inherit; font-size: 12px; font-weight: 600; letter-spacing: .1em;
    text-transform: uppercase; }
  .options-btn[aria-expanded="true"] { border-color: var(--accent); color: var(--accent); }
  /* The rotation note is reference text. It stays inside the options sheet and
     only takes a row on the page when the attempt is a drill, where it names
     the scope and carries the clear-misses action. */
  .draw-note { padding: 8px max(16px, env(safe-area-inset-right)) 8px max(16px, env(safe-area-inset-left)); }
  .draw-note:not(.scoped) { display: none; }

  /* ---- bottom sheets ---- */
  .sheet { position: fixed; left: 0; right: 0; bottom: 0; z-index: 60; width: auto;
    max-height: 85vh; max-height: 85dvh; overflow-y: auto; overscroll-behavior: contain;
    background: var(--surface); border: 1px solid var(--border-strong); border-bottom: 0;
    border-radius: 18px 18px 0 0; padding-bottom: env(safe-area-inset-bottom);
    transform: translateY(100%); visibility: hidden;
    transition: transform .26s cubic-bezier(.2, .8, .2, 1), visibility 0s linear .26s; }
  .sheet.open { transform: none; visibility: visible;
    transition: transform .26s cubic-bezier(.2, .8, .2, 1); }
  /* Grabber: the platform cue that this surface slides and dismisses. */
  .sheet::before { content: ""; display: block; flex-shrink: 0; width: 36px; height: 4px;
    margin: 8px auto 0; border-radius: 2px; background: var(--border-strong); }
  .sheet-backdrop { display: block; position: fixed; inset: 0; z-index: 55;
    background: rgba(0, 0, 0, .6); }
  .sheet-backdrop[hidden] { display: none; }
  .sheet-close { display: inline-flex; align-items: center; justify-content: center;
    position: absolute; top: 10px; right: 8px; width: 44px; height: 44px;
    background: none; border: 0; border-radius: var(--r-md); color: var(--muted);
    font-size: 18px; cursor: pointer; }
  .sheet-close:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; }
  .sheet-title { display: block; margin: 0; padding: 16px 52px 2px 0; font-size: 11.5px;
    font-weight: 600; letter-spacing: .167em; text-transform: uppercase; color: var(--accent); }

  /* Options sheet: the header's control row, stacked full width. */
  .mode-controls.sheet { display: flex; flex-direction: column; flex-wrap: nowrap;
    align-items: stretch; gap: 12px; max-width: none;
    padding: 0 max(16px, env(safe-area-inset-right)) calc(20px + env(safe-area-inset-bottom))
             max(16px, env(safe-area-inset-left)); }
  .mode-controls.sheet > * { order: 3; }
  .mode-controls.sheet::before { order: -1; }
  .mode-controls.sheet .sheet-title { order: 0; }
  .mode-controls.sheet .mode-toggle:not(.length-toggle) { order: 1; }
  .mode-controls.sheet .mode-hint { order: 2; margin: -6px 0 4px; }
  .mode-controls.sheet .sheet-note { order: 9; }
  .mode-controls.sheet .mode-toggle { display: flex; width: 100%; margin-left: 0; }
  .mode-controls.sheet .mode-toggle button { flex: 1 1 0; padding: 10px 8px; font-size: 12px; }
  .mode-controls.sheet .focus-select { margin-left: 0; max-width: none; width: 100%;
    height: 48px; padding: 0 12px; text-transform: none; letter-spacing: normal; font-weight: 500; }
  .mode-controls.sheet .nav-btn { display: flex; align-items: center; justify-content: center;
    width: 100%; margin-left: 0; min-height: 48px; text-align: center; text-decoration: none; }
  .sheet-note { display: block; margin-top: 4px; padding-top: 14px; border-top: 1px solid var(--border);
    font-size: 13px; line-height: 1.55; color: var(--muted); }

  /* Navigator sheet: one numbered tile per question, coloured by state. */
  .sidebar.sheet { display: flex; flex-direction: column; overflow: hidden; min-width: 0;
    height: auto; max-height: 80vh; max-height: 80dvh; border-right: 0; padding-bottom: 0; }
  .sidebar.sheet .sidebar-header { border-bottom: 0; padding: 16px 60px 4px 16px; }
  .sidebar-scroll { padding: 4px max(16px, env(safe-area-inset-right)) 16px max(16px, env(safe-area-inset-left));
    overscroll-behavior: contain; }
  .domain-group { display: grid; grid-template-columns: repeat(auto-fill, minmax(52px, 1fr));
    gap: 8px; margin-bottom: 4px; }
  .domain-label { grid-column: 1 / -1; padding: 12px 0 2px; }
  .q-btn { justify-content: center; padding: 0; border: 1px solid var(--border-strong);
    border-radius: var(--r-md); color: var(--fg-soft); font-weight: 600;
    font-variant-numeric: tabular-nums; }
  .q-btn .q-dot { display: none; }
  .q-btn.answered { background: var(--surface-2); color: var(--accent); }
  .q-btn.answered-correct { background: var(--good-soft); border-color: var(--good); }
  .q-btn.answered-wrong { background: var(--bad-soft); border-color: var(--bad); }
  /* Colour alone does not tell right from wrong. */
  .q-btn.answered-correct::after { content: "\\2713"; margin-left: 3px; font-size: 11px; }
  .q-btn.answered-wrong::after { content: "\\2715"; margin-left: 3px; font-size: 10px; }
  .q-btn.active { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); }
  .sheet-foot { display: block; flex-shrink: 0; border-top: 1px solid var(--border);
    padding: 12px max(16px, env(safe-area-inset-right)) calc(12px + env(safe-area-inset-bottom))
             max(16px, env(safe-area-inset-left)); }
  .sheet-foot .nav-btn { width: 100%; min-height: 48px; }
  .sheet-foot .nav-btn[hidden] { display: none; }

  /* ---- question page ---- */
  .shell { display: block; overflow: visible; }
  .main { display: flex; flex-direction: column; overflow: visible; }
  .content { order: 1; overflow: visible;
    padding: 20px max(16px, env(safe-area-inset-right)) 24px max(16px, env(safe-area-inset-left)); }
  /* Thumb bar: Prev · position (opens the navigator) · Next. Finish takes
     Next's slot on the last question and lives in the navigator otherwise. */
  .topbar { order: 2; display: block; position: sticky; bottom: 0; z-index: 5;
    padding: 10px max(12px, env(safe-area-inset-right)) calc(10px + env(safe-area-inset-bottom))
             max(12px, env(safe-area-inset-left));
    background: var(--surface); border-top: 1px solid var(--border); border-bottom: 0; }
  .q-progress { display: block; position: absolute; left: 0; right: 0; top: -1px; height: 2px; }
  .q-progress > div { width: 0; height: 100%; background: var(--accent); transition: width .2s; }
  .topbar-title, .q-counter { display: none; }
  .topbar-nav { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr);
    column-gap: 8px; row-gap: 4px; align-items: stretch; width: 100%; }
  .exam-timer { grid-column: 1 / -1; order: -1; text-align: center; font-size: 12px; }
  #prevBtn { order: 1; }
  .nav-toggle { display: inline-flex; order: 2; align-items: center; justify-content: center;
    gap: 6px; min-width: 88px; padding: 0 10px; background: none; color: var(--fg);
    border: 1px solid transparent; border-radius: var(--r-md); cursor: pointer;
    font-family: inherit; font-size: 14px; font-weight: 600; font-variant-numeric: tabular-nums; }
  .nav-toggle:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  .nav-toggle-caret { font-size: 9px; color: var(--muted); }
  #nextBtn, .topbar-nav .finish { order: 3; }
  .topbar-nav:not(.on-last) .finish, .topbar-nav.on-last #nextBtn { display: none; }
  .topbar-nav .nav-btn { padding: 8px 6px; text-align: center; line-height: 1.2;
    letter-spacing: .06em; }
  .q-scenario { display: block; width: fit-content; margin-left: 0; }
  /* The summary's three counts: score across, correct and incorrect beneath. */
  .score-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .score-card.total { grid-column: 1 / -1; }
  .score-card { padding: 16px 10px; }
  .ds-row { flex-wrap: wrap; }
  .ds-name { flex-basis: 100%; }
  .ds-bar { flex: 1; min-width: 140px; }

  /* ---- question bank ---- */
  .shell.bank .content { padding-bottom: calc(96px + env(safe-area-inset-bottom)); }
  .toc-fab { display: inline-flex; align-items: center; position: fixed; z-index: 30;
    right: max(16px, env(safe-area-inset-right)); bottom: calc(16px + env(safe-area-inset-bottom));
    min-height: 48px; padding: 0 20px; background: var(--fg); color: var(--bg); border: 0;
    border-radius: var(--r-md); box-shadow: 0 6px 20px rgba(0, 0, 0, .45); cursor: pointer;
    font-family: inherit; font-size: 12px; font-weight: 600; letter-spacing: .1em;
    text-transform: uppercase; }
  .toc-fab:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  .toc-group, .toc-sub { min-height: 44px; align-items: center; }
  .browse-head, .browse-list, .br-empty { max-width: none; }
  .browse-head .focus-select { height: 44px; text-transform: none; letter-spacing: normal; font-weight: 500; }
  .browse-search { height: 44px; }
  .br-head { padding: 10px 12px; gap: 8px; }
  .br-stem { flex-basis: 100%; }
}

@media (max-width: 420px) {
  /* At 320px the Spanish and Portuguese labels ("Finalizar y revisar") are the
     widest in the thumb bar; tighter tracking keeps them to two lines. */
  .topbar-nav .nav-btn { letter-spacing: 0; font-size: 11px; }
  .nav-toggle { min-width: 76px; }
  .wrong-item { display: block; }
  .wrong-item .wi-n { margin-bottom: 4px; }
  .browse-head h1 { font-size: 1.15rem; }
  .br-tag { font-size: 0.6rem; }
}

/* Boot skeleton: the shape of a question card, held until the bank fetch
   resolves and the first render replaces it. The option blocks are sized to a
   phone-width option (where a question runs to about 1100px), so the swap costs
   the difference between this outline and that question rather than its height. */
.skeleton { max-width: 820px; }
.sk-status { font-size: 13px; color: var(--muted); margin-bottom: 18px; }
.sk-bar { background: var(--surface-2); border-radius: var(--r-sm); height: 14px;
  margin-bottom: 12px; animation: sk-pulse 1.4s ease-in-out infinite; }
.sk-bar.tall { height: 22px; margin-bottom: 20px; }
.sk-bar.w80 { width: 80%; }
.sk-bar.w60 { width: 60%; }
.sk-opt { height: 96px; border: 1px solid var(--border); border-radius: var(--r-md);
  margin-bottom: 10px; animation: sk-pulse 1.4s ease-in-out infinite; }
@keyframes sk-pulse { 0%, 100% { opacity: 1; } 50% { opacity: .55; } }
.bank-error { max-width: 820px; color: var(--bad); font-size: 15px; line-height: 1.6; }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: 0.01ms !important; }
  .sk-bar, .sk-opt { animation: none; }
}
"""

JS = r"""
// The bank ships as a sibling JSON file fetched at boot, not as 1.3 MB of
// inline object literal the parser must chew through before first paint. A
// practice page and its bank twin name the same content-hashed URL, so the
// second page of a session reuses the first one's download.
const BANK_URL = "__BANK_URL__";
// Filled in place by installBank rather than reassigned: every function below
// closes over this array, and so does the test harnesses' exported view of it.
const QUESTIONS = [];
// Option letters come from the bank, but an imported item may ship without
// them. Filling them in here — A..H, in the order the options are written —
// is what lets everything downstream (the answer key, the review pane, browse
// mode) key on a letter regardless of how many options an item carries.
const LETTERS = "ABCDEFGH";
function installBank(items) {
  QUESTIONS.length = 0;
  for (const q of items) QUESTIONS.push(q);
  QUESTIONS.forEach(q => (q.options || []).forEach((o, i) => {
    if (!o.letter) o.letter = LETTERS.charAt(i) || String(i + 1);
  }));
}
const DOMAINS = __DOMAINS__;
// Bank pages group rows by GROUPS when a track supplies them (Foundations:
// score-report themes, which cut across domains); otherwise by domain.
const GROUPS = __GROUPS__;
// CCAF score-report objective IDs map to the official subdomains carried by
// each question. The report drill uses this bridge without copying a report.
const REPORT_SUBDOMAINS = __REPORT_SUBDOMAINS__;
const LEGACY_TASKS = __LEGACY_TASKS__;
__REPORT_MIGRATION__
// The exam this page drills. A saved report record carries the exam it was
// read from, and a page adopts only records for its own exam, so a
// Foundations report can never drive a Professional targeted draw.
const OWN_EXAM_CODE = "__EXAM_CODE__";
const BANK_ONLY = __BANK_ONLY__;
const T = __UI__;
const PASS_PCT = __PASS__;          // per-domain bar coloring threshold (%)
const PASS_SCORE = __PASS_SCORE__;  // overall cut score on the 100–1000 scale
// The published weights apply to scored questions only.
const PER_DOMAIN = __PER_DOMAIN__;
const UNSCORED = __UNSCORED__;
const EXAM_MINUTES = __EXAM_MINUTES__;  // the sitting the draw note promises
// A quick drill draws about a third of the full attempt: per domain, the full
// count over QUICK_DIVISOR, rounded, floored at one item so every domain the
// full draw covers stays present. Deriving it from PER_DOMAIN keeps the full
// draw the single source of the weighting.
const QUICK_DIVISOR = 3;
const BASE_STORE_KEY = "__STOREKEY__";
const TARGETED_MODE = typeof window !== "undefined" &&
  new URLSearchParams(window.location.search).get("targeted") === "1";
const STORE_KEY = TARGETED_MODE ? BASE_STORE_KEY + ":targeted" : BASE_STORE_KEY;
const REPORT_TARGET_KEY = "ccaf-score-report-target";
const REPORT_CLEARED_KEY = "ccaf-score-report-target:cleared";
// Bumped when a saved attempt stops being valid — a blueprint revision that
// changes the per-domain draw, a change to the shape of a stored answer, or a
// new field the order validation depends on (the domain focus in version 3).
// An older payload is dropped, which resets an attempt in progress once.
const STORE_VERSION = 3;
// Per-question miss counts, namespaced under the page's own store key so the
// tracks never read each other's weak spots. `{ id: { n, t } }`: how
// many times the item was answered wrong, and when it was last graded.
const MISS_KEY = STORE_KEY + ":misses";
const MISS_VERSION = 1;

let persistenceUnavailable = false;

function storage(kind) {
  try {
    if (typeof window !== "undefined") return kind === "local" ? window.localStorage : window.sessionStorage;
    return kind === "local" && typeof localStorage !== "undefined" ? localStorage
      : (kind === "session" && typeof sessionStorage !== "undefined" ? sessionStorage : null);
  } catch (e) { return null; }
}
function readStored(kind, key) {
  const store = storage(kind);
  if (!store) return { available: false, raw: null };
  try { return { available: true, raw: store.getItem(key) }; }
  catch (e) { return { available: false, raw: null }; }
}
function writeStored(kind, key, raw) {
  const store = storage(kind);
  if (!store) return false;
  try {
    store.setItem(key, raw);
    return store.getItem(key) === raw;
  } catch (e) { return false; }
}
function removeStored(kind, key) {
  const store = storage(kind);
  if (!store) return false;
  try {
    store.removeItem(key);
    return store.getItem(key) === null;
  } catch (e) { return false; }
}

function loadMisses() {
  try {
    const raw = storage("local")?.getItem(MISS_KEY);
    if (!raw) return {};
    const d = JSON.parse(raw);
    if (!d || d.v !== MISS_VERSION || !d.items || typeof d.items !== "object") return {};
    return d.items;
  } catch (e) { return {}; }
}
function saveMisses(items) {
  const raw = JSON.stringify({ v: MISS_VERSION, items: items });
  if (!writeStored("local", MISS_KEY, raw)) {
    persistenceUnavailable = true;
    updateModeHint();
  }
}

let reportRecordCache;
let reportRecordSource = null;
let reportMigratedFromSession = false;
function parseReportRecord(raw) {
  if (!raw) return null;
  try {
    const d = JSON.parse(raw);
    // v1 was session-only for CCAR-F. v2 named the exam, but carried
    // objective IDs from the previous blueprint.
    const identity = d && d.v === 1 && OWN_EXAM_CODE === "CCAR-F"
      ? { code: "CCAR-F", name: "Claude Certified Architect Foundations" }
      : (d && (d.v === 2 || d.v === 3) && d.examIdentity && d.examIdentity.code === OWN_EXAM_CODE
          ? { code: OWN_EXAM_CODE, name: String(d.examIdentity.name || "") }
          : null);
    if (!identity) return null;
    const scores = migrateScores(d, LEGACY_TASKS, REPORT_SUBDOMAINS);
    return scores ? { examIdentity: identity, scores } : null;
  } catch (e) { return null; }
}
function serializeReportRecord(record) {
  return JSON.stringify({ v: 3, examIdentity: record.examIdentity, scores: record.scores });
}
function parseHashReportRecord() {
  try {
    if (typeof window === "undefined" || !window.location || !window.location.hash) return null;
    const match = String(window.location.hash).match(/#r=([A-Za-z0-9\-_]+)/);
    if (!match) return null;
    const padded = match[1].replace(/-/g, "+").replace(/_/g, "/");
    const json = decodeURIComponent(escape(atob(padded)));
    return parseReportRecord(json);
  } catch (e) { return null; }
}
function migrateSessionAttempt(forceSession) {
  const session = storage("session");
  if (!session) return false;
  let sessionRaw = null, localRaw = null;
  try {
    sessionRaw = session.getItem(STORE_KEY);
    localRaw = storage("local")?.getItem(STORE_KEY) ?? null;
  } catch (e) {
    persistenceUnavailable = true;
    return false;
  }
  if (!sessionRaw || (!forceSession && localRaw)) return true;
  if (writeStored("local", STORE_KEY, sessionRaw)) return removeStored("session", STORE_KEY);
  persistenceUnavailable = true;
  return false;
}
function reportRecord() {
  if (reportRecordCache !== undefined) return reportRecordCache;
  reportRecordCache = null;
  reportRecordSource = null;
  reportMigratedFromSession = false;
  if (!TARGETED_MODE || !Object.keys(REPORT_SUBDOMAINS || {}).length) return null;

  // Import shared scores only at boot. Storage events must respect a newer
  // report or deletion made in another tab, even if the hash is still here.
  if (!booted && window.location.hash?.startsWith("#r=")) {
    const hashed = parseHashReportRecord();
    if (!hashed) return null;
    reportRecordCache = hashed;
    reportRecordSource = "local";
    const canonical = serializeReportRecord(hashed);
    if (!writeStored("local", REPORT_TARGET_KEY, canonical)) persistenceUnavailable = true;
    else {
      removeStored("local", REPORT_CLEARED_KEY);
      try {
        window.history?.replaceState(window.history.state, "", window.location.pathname + window.location.search);
      } catch (e) { /* Some embedded browsers cannot update history. */ }
    }
    removeStored("session", REPORT_TARGET_KEY);
    removeStored("session", STORE_KEY);
    return reportRecordCache;
  }

  const durable = readStored("local", REPORT_TARGET_KEY);
  if (!durable.available) persistenceUnavailable = true;
  const durableRecord = parseReportRecord(durable.raw);
  if (durableRecord) {
    reportRecordCache = durableRecord;
    reportRecordSource = "local";
    const canonical = serializeReportRecord(durableRecord);
    if (durable.raw !== canonical && !writeStored("local", REPORT_TARGET_KEY, canonical)) persistenceUnavailable = true;
    // Once a durable report exists, a session copy is stale and must not win.
    removeStored("session", REPORT_TARGET_KEY);
    removeStored("session", STORE_KEY);
    return reportRecordCache;
  }

  // A different exam's record or an ambiguous migration must survive.
  if (durable.raw) return null;

  // Explicit deletion leaves a local tombstone so a stale session tab cannot
  // resurrect the report after the durable record has been removed.
  if (readStored("local", REPORT_CLEARED_KEY).raw) {
    removeStored("session", REPORT_TARGET_KEY);
    removeStored("session", STORE_KEY);
    return null;
  }

  const session = readStored("session", REPORT_TARGET_KEY);
  const sessionRecord = parseReportRecord(session.raw);
  if (!sessionRecord) return null;
  reportRecordCache = sessionRecord;
  reportRecordSource = "session";
  reportMigratedFromSession = true;
  const canonical = serializeReportRecord(sessionRecord);
  // Migrate the report and this tab's current targeted attempt together. If
  // an old local attempt exists, session progress is the authoritative one.
  if (writeStored("local", REPORT_TARGET_KEY, canonical)) {
    removeStored("session", REPORT_TARGET_KEY);
    reportRecordSource = migrateSessionAttempt(true) ? "local" : "session";
  } else persistenceUnavailable = true;
  return reportRecordCache;
}
function reportScores() {
  const record = reportRecord();
  return record ? record.scores : null;
}
function reportScoreSignature() {
  const record = reportRecord();
  return record ? JSON.stringify(Object.keys(record.scores).sort().map(id => [id, record.scores[id]])) : null;
}

// Increase practice weight from 1× at 100% to 5× at 0% for either a
// whole section or an individual objective.
function practiceWeight(score) { return 1 + (100 - score) / 25; }

function reportWeight(q) {
  const scores = reportScores();
  if (!scores || !q || !q.task_id) return 1;
  const values = Object.keys(REPORT_SUBDOMAINS)
    .filter(id => String(REPORT_SUBDOMAINS[id]) === String(q.task_id) && scores[id] !== undefined)
    .map(id => scores[id]);
  if (!values.length) return 1;
  // Multiple score-report objectives can share one official subdomain. Using
  // the weakest reviewed value keeps that bucket useful without inventing a
  // finer question mapping than the bank actually carries.
  return practiceWeight(Math.min(...values));
}

// A section result expands to the same score for every objective in that
// domain. Weighting only within it would cancel the signal. Keep the normal
// quota for incomplete/mixed reports as the starting weight, and let the
// item sampler handle differences between individual objectives.
function reportQuotas(base, available) {
  const scores = reportScores();
  if (!scores) return base;
  const domains = Object.keys(base).filter(d => base[d] > 0);
  const weights = {}, counts = {};
  for (const d of domains) {
    const values = Object.keys(REPORT_SUBDOMAINS)
      .filter(id => REPORT_SUBDOMAINS[id].startsWith(d + "."))
      .map(id => scores[id]);
    const uniform = values[0] !== undefined && values.every(v => v === values[0]);
    weights[d] = base[d] * (uniform ? practiceWeight(values[0]) : 1);
    counts[d] = 1;
  }
  // One seat per domain, then highest averages (D'Hondt). Skip exhausted
  // domains, breaking ties in blueprint order so reloads use the same mix.
  const total = Object.values(base).reduce((sum, n) => sum + n, 0);
  for (let i = domains.length; i < total; i++) {
    let best, priority = -1;
    for (const d of domains) {
      if (counts[d] >= available[d]) continue;
      const next = weights[d] / (counts[d] + 1);
      if (next > priority) { best = d; priority = next; }
    }
    counts[best]++;
  }
  return counts;
}

function weightedSample(items, count) {
  const pool = items.map(q => ({ q, weight: reportWeight(q) })), picked = [];
  while (pool.length && picked.length < count) {
    const total = pool.reduce((sum, item) => sum + item.weight, 0);
    let cursor = Math.random() * total;
    let index = pool.length - 1;
    for (let i = 0; i < pool.length; i++) {
      cursor -= pool[i].weight;
      if (cursor <= 0) { index = i; break; }
    }
    picked.push(pool.splice(index, 1)[0].q);
  }
  return picked;
}

// The weak-spot draw: every question missed at least once, most-missed first,
// oldest first among ties so a stale miss resurfaces before a fresh one. It is
// capped at the full draw size — a candidate with 200 misses still gets an
// attempt the length of a real one.
function missedIds() {
  const m = loadMisses();
  const ids = Object.keys(m).filter(id => (m[id] && m[id].n > 0) && qById(id));
  ids.sort((a, b) => (m[b].n - m[a].n) || ((m[a].t || 0) - (m[b].t || 0)) ||
                     (a < b ? -1 : a > b ? 1 : 0));
  return ids.slice(0, examSize("full", "all"));
}

// Record one graded item. Called once per question per attempt (state.graded
// is the guard, and it is saved with the attempt so a reload cannot double
// count): in study mode the moment the answer completes and reveals, in exam
// mode when the attempt is scored.
function noteResult(q, ans) {
  if (!q || state.graded[q.id]) return;
  const touched = Array.isArray(ans) ? ans.length > 0 : (ans !== undefined && ans !== null);
  if (!touched) return;
  state.graded[q.id] = true;
  const m = loadMisses();
  const cur = m[q.id];
  if (!isCorrect(q, ans)) m[q.id] = { n: ((cur && cur.n) || 0) + 1, t: Date.now() };
  else if (cur) cur.t = Date.now();
  else return;   // a first-time correct answer is not a weak spot to remember
  saveMisses(m);
}

// `length` ("full" | "quick") defaults to the attempt in progress. load()
// passes it explicitly: a saved payload must be checked against its own
// length, never against whatever the live state happens to be.
function drawCount(domain, length) {
  const full = PER_DOMAIN[domain] ?? 0;
  if ((length || state.length) !== "quick") return full;
  return full > 0 ? Math.max(1, Math.round(full / QUICK_DIVISOR)) : 0;
}

// The draw actually achievable per domain: the requested count, capped by how
// many questions that domain holds (so it never over-draws a small domain).
// A domain focus overrides the draw: the attempt holds every bank question of
// that one domain, so the candidate can drill it exhaustively. `focus`
// defaults to the attempt in progress; pass "all" explicitly to describe the
// full-draw lengths regardless of the live state (the length toggle labels).
function drawPerDomain(length, focus) {
  if (focus === undefined) focus = state.focus;
  if (focus === "misses") {
    const out = {};
    missedIds().forEach(id => { const d = qById(id).domain; out[d] = (out[d] || 0) + 1; });
    return out;
  }
  if (focus !== "all" && focus !== "report") {
    const out = {};
    out[focus] = QUESTIONS.filter(q => String(q.domain) === String(focus)).length;
    return out;
  }
  const byDomain = {};
  QUESTIONS.forEach(q => { byDomain[q.domain] = (byDomain[q.domain] || 0) + 1; });
  const out = {};
  Object.keys(byDomain).forEach(d => { out[d] = Math.min(byDomain[d], drawCount(d, length)); });
  return focus === "report" ? reportQuotas(out, byDomain) : out;
}

function unscoredCount(length = state.length, focus = state.focus) {
  return length === "full" && focus === "all" ? UNSCORED : 0;
}

function examSize(length, focus) {
  return Object.values(drawPerDomain(length, focus)).reduce((s, c) => s + c, unscoredCount(length, focus));
}

// ---- answer shape --------------------------------------------------------
// Single-response items store a letter ("B"); multiple-response items store an
// array of letters (["A","C"]) and carry an array `correct`. Everything below
// branches on that so both shapes share one engine.
function isMulti(q) { return Array.isArray(q.correct); }
function selectCount(q) { return isMulti(q) ? q.correct.length : 1; }

function asLetters(v) {
  if (v === undefined || v === null) return [];
  return (Array.isArray(v) ? v.slice() : [v]).sort();
}

// "Answered" means a *complete* answer of the shape this item expects: one
// letter, or exactly the required number of letters. A partly-filled multi item
// does not count as answered, and neither does a stored value of the wrong
// shape — that is stale state from an item that changed response type.
function hasAnswer(q, ans) {
  if (ans === undefined || ans === null) return false;
  if (Array.isArray(ans) !== isMulti(q)) return false;
  return Array.isArray(ans) ? ans.length === selectCount(q) : true;
}

// This practice bank scores multiple-response items all-or-nothing.
function isCorrect(q, ans) {
  if (!hasAnswer(q, ans)) return false;
  const a = asLetters(ans), c = asLetters(q.correct);
  return a.length === c.length && a.every((v, i) => v === c[i]);
}

function isChosenLetter(ans, letter) {
  if (ans === undefined || ans === null) return false;
  return Array.isArray(ans) ? ans.indexOf(letter) >= 0 : ans === letter;
}

function letterLabel(v) { return asLetters(v).join(", "); }

// ---- grading -------------------------------------------------------------
// "incomplete" is a multiple-response item with some but not all of its letters
// picked. It is not an answer, so it scores as incorrect — and it must still
// reach the review pane, or the candidate never sees the rationale.
function classify(q, ans) {
  if (!hasAnswer(q, ans)) return "incomplete";
  return isCorrect(q, ans) ? "correct" : "incorrect";
}

// Tally one attempt. Pure on purpose: the summary screen below only renders
// what this returns, so the regression harness can check the bucketing.
function tallyAttempt(active, answers) {
  const domStat = {}, wrongByDomain = {};
  let answered = 0, correct = 0;
  active.forEach(q => {
    domStat[q.domain] = domStat[q.domain] || { correct: 0, total: 0 };
    domStat[q.domain].total++;
    const ans = answers[q.id];
    const verdict = classify(q, ans);
    if (verdict !== "incomplete") answered++;
    if (verdict === "correct") { correct++; domStat[q.domain].correct++; return; }
    (wrongByDomain[q.domain] = wrongByDomain[q.domain] || [])
      .push({ q: q, chosen: ans, verdict: verdict });
  });
  const total = active.length;
  return { total: total, answered: answered, correct: correct,
           wrong: answered - correct, unanswered: total - answered,
           domStat: domStat, wrongByDomain: wrongByDomain };
}

// `focus` ("all" | a domain id | "misses" | "report") scopes an attempt: "all" draws
// across every domain, a domain id drills that domain's whole bank, "misses"
// draws the questions this candidate has answered wrong before, and "report"
// keeps the normal domain coverage while weighting weaker reviewed objectives.
// It persists like the attempt length, and the order validation below reads it
// from the payload.
// `graded` holds the ids already folded into the miss counts for this attempt,
// so answering in study mode and then finishing cannot count one item twice.
// `browse` is the bank-browser filter; it is view state, so it is not saved.
const state = { current: 0, answers: {}, order: [], unscored: [], mode: "study", length: "full",
                focus: "all", reportSignature: null, graded: {}, elapsed: 0,
                browse: { domain: "all", q: "", sub: null } };
// The header controls are live in the markup before the bank arrives. Until
// init() has restored or drawn an attempt there is nothing for them to act on,
// and acting anyway would overwrite the saved attempt with an empty one.
let booted = false;

// ---- persistence ---------------------------------------------------------
function save() {
  const currentSignature = state.focus === "report" ? reportScoreSignature() : null;
  // A report can be deleted or replaced in another tab while this attempt is
  // open. Refusing this stale write prevents it from recreating old study data.
  if (state.focus === "report" && state.reportSignature !== currentSignature) return false;
  const raw = JSON.stringify(
    { v: STORE_VERSION, answers: state.answers, order: state.order, unscored: state.unscored,
      mode: state.mode, length: state.length, focus: state.focus,
      graded: state.graded, current: state.current, elapsed: state.elapsed,
      reportSignature: state.focus === "report" ? state.reportSignature : null });
  if (!writeStored("local", STORE_KEY, raw)) {
    persistenceUnavailable = true;
    updateModeHint();
    return false;
  }
  return true;
}
function load() {
  try {
    let stored = readStored("local", STORE_KEY);
    // A session attempt is only eligible while its report is also being
    // migrated. A durable report makes any session attempt stale.
    if (TARGETED_MODE && reportRecordSource === "session") {
      const sessionStored = readStored("session", STORE_KEY);
      if (sessionStored.raw) stored = sessionStored;
    }
    if (!stored.raw) return null;
    const raw = stored.raw;
    const d = JSON.parse(raw);
    // A payload from a different version is discarded, not migrated. A payload
    // written before versioning existed carries no stamp: it is still accepted,
    // because nothing about it is known to be stale and the checks below
    // validate it on its own terms. That keeps attempts in progress alive.
    if (d.v !== undefined && d.v !== STORE_VERSION) return null;
    // The payload's own length decides which draw the order must match, so a
    // saved attempt of one length can never be misread as the other. A payload
    // from before the quick drill existed carries no length: it is a full
    // attempt, the only length that engine could draw.
    const length = d.length === "quick" ? "quick" : "full";
    const elapsed = Number.isFinite(d.elapsed) && d.elapsed >= 0 ? d.elapsed : 0;
    // Same for the focus: a drill of one domain must be checked against that
    // domain's bank, never against the full draw. A payload from before the
    // domain drill existed carries no focus: it drew across every domain.
    const focus = d.focus === undefined ? "all" : d.focus;
    if (focus !== "all" && focus !== "misses" && focus !== "report" &&
        !QUESTIONS.some(q => String(q.domain) === String(focus))) return null;
    if (focus === "report") {
      const signature = reportScoreSignature();
      // Pre-persistence targeted attempts had no signature. They are safe to
      // adopt only as part of the paired session migration; every durable
      // attempt written now carries a signature and is invalidated on change.
      if (!signature || (d.reportSignature === undefined && !reportMigratedFromSession) ||
          (d.reportSignature !== undefined && d.reportSignature !== signature)) return null;
      d.reportSignature = signature;
    }
    const ids = new Set(QUESTIONS.map(q => q.id));
    if (!Array.isArray(d.order) || !d.order.every(id => ids.has(id))) return null;
    const drawn = new Set(d.order);
    if (drawn.size !== d.order.length) return null;
    // A reload must preserve exactly which questions count. Older payloads
    // without this field are still usable for draws that have no extras.
    if (d.unscored === undefined) d.unscored = [];
    if (!Array.isArray(d.unscored) || d.unscored.length !== unscoredCount(length, focus) ||
        new Set(d.unscored).size !== d.unscored.length || !d.unscored.every(id => drawn.has(id))) return null;
    if (focus === "misses") {
      // A weak-spot drill is drawn from a set that grows as the candidate
      // answers, so its composition cannot be recomputed and compared — doing
      // so would throw the attempt away on the first new miss. What still
      // holds: real ids, no repeats, and never longer than a full draw.
      if (!d.order.length || d.order.length > examSize("full", "all")) return null;
    } else {
      // Order is valid only if it still matches that length's attempt size.
      if (d.order.length !== examSize(length, focus)) return null;
      // The total survives a blueprint revision that only moves items between
      // domains, so check the per-domain mix too. Without this a returning
      // candidate keeps the old weighting under a note that claims the new one.
      // In a drill the same check pins the order to the focused domain's bank.
      const want = drawPerDomain(length, focus), got = {};
      d.order.forEach(id => {
        if (d.unscored.includes(id)) return;
        const q = qById(id);
        got[q.domain] = (got[q.domain] || 0) + 1;
      });
      if (Object.keys(want).some(d2 => (got[d2] || 0) !== want[d2])) return null;
    }
    d.length = length;
    d.focus = focus;
    d.elapsed = elapsed;
    d.reportSignature = focus === "report" ? d.reportSignature : null;
    return d;
  } catch (e) { return null; }
}

function resetAfterReportStorageChange() {
  if (!TARGETED_MODE) return;
  const signature = reportScoreSignature();
  if (state.focus === "report" && state.reportSignature === signature) return;
  state.focus = signature ? "report" : "all";
  state.reportSignature = signature;
  buildFocusOptions();
  restart(false);
}

function onReportStorageChange(event) {
  if (event.key !== REPORT_TARGET_KEY && event.key !== REPORT_CLEARED_KEY) return;
  reportRecordCache = undefined;
  reportRecordSource = null;
  reportMigratedFromSession = false;
  resetAfterReportStorageChange();
}

// ---- order ---------------------------------------------------------------
function shuffle(ids) {
  for (let i = ids.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [ids[i], ids[j]] = [ids[j], ids[i]];
  }
  return ids;
}

// Fill the scored quotas first. For a full exam with hidden items, draw
// extras from the remaining bank and shuffle all positions together.
function shuffleOrder() {
  state.unscored = [];
  // Weak-spot order is ranked, not random: most-missed first is the point.
  if (state.focus === "misses") return missedIds();
  const byDomain = {};
  QUESTIONS.forEach(q => { (byDomain[q.domain] = byDomain[q.domain] || []).push(q.id); });
  const order = [], remaining = [];
  const quotas = drawPerDomain();
  const domains = state.focus !== "all" && state.focus !== "report"
    ? [String(state.focus)].filter(d => byDomain[d] || byDomain[Number(d)] !== undefined)
    : Object.keys(byDomain).sort((a, b) => a - b);
  domains.forEach(d => {
    const key = byDomain[d] !== undefined ? d : Number(d);
    const ids = byDomain[key];
    if (state.focus === "report") {
      order.push(...weightedSample(ids.map(qById), quotas[key]).map(q => q.id));
      return;
    }
    shuffle(ids);
    const count = quotas[key];
    order.push(...ids.slice(0, count));
    if (unscoredCount()) remaining.push(...ids.slice(count));
  });
  if (unscoredCount()) {
    state.unscored = shuffle(remaining).slice(0, UNSCORED);
    return shuffle(order.concat(state.unscored));
  }
  return order;
}
function qById(id) { return QUESTIONS.find(q => q.id === id); }
function orderedQuestions() { return state.order.map(qById); }

// Everything below writes into innerHTML, and every string it writes is
// authored data. esc() runs first so a raw "<" in an item ("latency < 500 ms")
// stays text instead of becoming markup.
function esc(text) {
  if (text === undefined || text === null) return "";
  return String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function md(text) {
  if (!text) return "";
  return esc(text).replace(/`([^`]+)`/g, "<code>$1</code>")
                  .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
                  .replace(/\n/g, " ");
}

// ---- sidebar -------------------------------------------------------------
function buildSidebar() {
  const list = document.getElementById("sidebarList");
  list.innerHTML = "";
  document.getElementById("totalCount").textContent = state.order.length;
  const qs = orderedQuestions();
  // Both ranked misses and mixed full exams interleave domains.
  const groupLabel = state.focus === "misses" ? T.misses_label : (state.unscored.length ? T.focus_all : null);
  let curDomain = null, groupEl = null;
  qs.forEach((q, idx) => {
    const groupKey = groupLabel || q.domain;
    if (groupKey !== curDomain) {
      curDomain = groupKey;
      const sg = document.createElement("div");
      sg.className = "domain-group";
      const lbl = document.createElement("div");
      lbl.className = "domain-label";
      const dm = DOMAINS[q.domain];
      lbl.innerHTML = groupLabel
        ? "<span>" + esc(groupLabel) + "</span><span class='dl-weight'>" + qs.length + "</span>"
        : "<span>" + T.domain + " " + q.domain + " · " + esc(dm.name) +
          "</span><span class='dl-weight'>" + dm.weight + "%</span>";
      sg.appendChild(lbl);
      groupEl = sg;
      list.appendChild(sg);
    }
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "q-btn";
    btn.id = "sb-" + idx;
    btn.onclick = () => { closeSheet(); goto(idx); };
    btn.innerHTML = "<span class='q-dot'></span> " + (idx + 1);
    groupEl.appendChild(btn);
  });
}

function updateSidebar() {
  const qs = orderedQuestions();
  let answeredCount = 0;
  qs.forEach((q, idx) => {
    const btn = document.getElementById("sb-" + idx);
    if (!btn) return;
    btn.className = "q-btn";
    if (idx === state.current) btn.classList.add("active");
    const ans = state.answers[q.id];
    if (hasAnswer(q, ans)) {
      answeredCount++;
      if (state.mode === "exam") btn.classList.add("answered");
      else btn.classList.add(isCorrect(q, ans) ? "answered-correct" : "answered-wrong");
    }
  });
  document.getElementById("answeredCount").textContent = answeredCount;
  const fill = document.getElementById("qProgress");
  if (fill && fill.style) fill.style.width = (qs.length ? answeredCount / qs.length * 100 : 0) + "%";
}

// ---- question render -----------------------------------------------------
function renderQuestion(idx) {
  const qs = orderedQuestions();
  const q = qs[idx];
  const chosen = state.answers[q.id];
  // Study mode reveals only once the answer is complete — for a multi item that
  // means all N letters are selected, so partial picks stay editable.
  const reveal = hasAnswer(q, chosen) && state.mode === "study";

  document.getElementById("qCounter").textContent = (idx + 1) + " / " + qs.length;
  document.getElementById("qCounterM").textContent = (idx + 1) + " / " + qs.length;
  const prevBtn = document.getElementById("prevBtn");
  const nextBtn = document.getElementById("nextBtn");
  const finishBtn = document.getElementById("finishBtn");
  const onLast = idx === qs.length - 1;
  prevBtn.disabled = idx === 0;
  nextBtn.disabled = onLast;
  nextBtn.classList.toggle("primary", !onLast);
  finishBtn.classList.toggle("primary", onLast);
  document.getElementById("qNav").classList.toggle("on-last", onLast);

  const dm = DOMAINS[q.domain];
  const scenarioTag = q.scenario ? "<span class='q-scenario'>" + esc(q.scenario) + "</span>" : "";
  const situation = q.situation ? "<div class='q-situation'>" + md(q.situation) + "</div>" : "";

  // A multi item with all N picks in place: the remaining options are dimmed
  // and inert, so it reads as "deselect one first" instead of a dead click.
  const atCapacity = !reveal && isMulti(q) && hasAnswer(q, chosen);

  const optionsHtml = q.options.map(opt => {
    let cls = "option";
    const isChosen = isChosenLetter(chosen, opt.letter);
    if (reveal) {
      cls += " locked";
      if (opt.correct) cls += " correct";
      else if (isChosen) cls += " wrong";
      else cls += " dimmed";
    } else if (isChosen) {
      cls += " selected";
    } else if (atCapacity) {
      cls += " dimmed";
    }
    // In study mode after answering, show explanation for the correct option
    // and for the (wrong) one the user picked.
    const showExpl = reveal && opt.explanation && (opt.correct || isChosen);
    // A revealed option is inert for good, so `disabled` fits. An at-capacity
    // option is not: it becomes selectable again as soon as the candidate
    // deselects a letter, so it stays in the tab order and only reports itself
    // as unavailable. `disabled` here would hide it from keyboard and screen
    // reader users, and the visible hint below explains the state.
    const disabled = reveal ? " disabled"
                   : ((atCapacity && !isChosen) ? " aria-disabled='true'" : "");
    const expl = opt.explanation
      ? "<div class='opt-expl" + (showExpl ? " show" : "") + "'>" + md(opt.explanation) + "</div>"
      : "";
    return "<div class='" + cls + "' data-letter='" + opt.letter + "'>" +
      "<button type='button' class='option-head' aria-pressed='" + String(isChosen) + "'" + disabled +
        " onclick=\"answer('" + q.id + "','" + opt.letter + "')\">" +
        "<span class='opt-letter'>" + opt.letter + "</span>" +
        "<span class='opt-text'>" + md(opt.text) + "</span>" +
      "</button>" + expl + "</div>";
  }).join("");

  document.getElementById("qCard").innerHTML =
    "<div class='q-number'>" + T.question + " " + (idx + 1) + "</div>" +
    "<div><span class='q-domain'>" + T.domain + " " + q.domain + " · " + esc(dm.name) + "</span>" +
    scenarioTag + "</div>" +
    situation +
    "<div class='q-prompt'>" + md(q.question) + "</div>" +
    (isMulti(q)
      ? "<div class='q-select'>" + T.select_n.replace("{n}", selectCount(q)) + "</div>" +
        (atCapacity
          ? "<div class='q-select-hint'>" + T.select_full.replace("{n}", selectCount(q)) + "</div>"
          : "")
      : "") +
    "<div class='options'>" + optionsHtml + "</div>";
}

function answer(id, letter) {
  const q = qById(id);
  const n = selectCount(q);
  const locked = state.mode === "study" && hasAnswer(q, state.answers[id]);
  if (locked) return;
  if (typeof announce === "function") announce(T.answer_recorded);

  if (n === 1) {
    state.answers[id] = letter;
  } else {
    // Toggle within the allowed number of selections. Re-clicking a chosen
    // letter removes it, so a candidate can correct a pick before completing.
    const cur = Array.isArray(state.answers[id]) ? state.answers[id].slice() : [];
    const at = cur.indexOf(letter);
    if (at >= 0) cur.splice(at, 1);
    else if (cur.length < n) cur.push(letter);
    // At capacity on an unpicked letter: nothing changes, so return before the
    // re-render. Repainting the card would throw away the keyboard focus.
    else return;
    state.answers[id] = cur;
  }
  // Study mode reveals the answer as soon as it is complete — that reveal is
  // the grading the candidate sees, so the weak-spot record follows it. Exam
  // mode stays editable until the attempt is scored, so it records there.
  if (state.mode === "study" && hasAnswer(q, state.answers[id])) {
    noteResult(q, state.answers[id]);
    updateMissesUI();
  }
  save();
  renderQuestion(state.current);
  updateSidebar();
}

function navigate(dir) {
  const from = state.current;
  goto(state.current + dir);
  if (state.current !== from) slideCard(dir);
}

// A short slide in the direction of travel, so a swipe or a Next tap reads as
// moving through a deck rather than the page blinking. Phone only, and never
// under reduced motion.
function slideCard(dir) {
  if (!isPhone() || typeof document.querySelector !== "function") return;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const card = document.getElementById("qCard");
  if (!card || typeof card.animate !== "function") return;
  card.animate([{ transform: "translateX(" + (dir > 0 ? 28 : -28) + "px)", opacity: 0 },
                { transform: "none", opacity: 1 }],
               { duration: 180, easing: "cubic-bezier(.2, .8, .2, 1)" });
}

// Three screens now share the content pane, so showing one always hides the
// other two: a half-hidden browse list under a summary was the failure mode.
function showScreen(name) {
  ["questionScreen", "summaryScreen", "browseScreen"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.toggle("active", id === name);
  });
  const btn = document.getElementById("browseBtn");
  if (btn) btn.classList.toggle("active", name === "browseScreen");
}

function goto(idx) {
  const qs = orderedQuestions();
  if (idx < 0 || idx >= qs.length) return;
  // The sidebar can return to a question directly from the summary.
  if (document.getElementById("summaryScreen").classList.contains("active")) {
    setFinishHidden(false);
    syncTimer();
  }
  showScreen("questionScreen");
  state.current = idx;
  save();
  renderQuestion(idx);
  updateSidebar();
  if (typeof scrollQuestionIntoView === "function") scrollQuestionIntoView();
}

// The question pane scrolls on desktop and the document scrolls on a phone, so
// reset whichever one actually moved. Honors the page's reduced-motion rule.
function scrollQuestionIntoView() {
  if (typeof document === "undefined") return;
  const reduce = typeof matchMedia === "function" &&
    matchMedia("(prefers-reduced-motion: reduce)").matches;
  const behavior = reduce ? "auto" : "smooth";
  if (typeof document.querySelector !== "function") return;
  const content = document.querySelector(".content");
  if (content && content.scrollHeight > content.clientHeight + 4) {
    content.scrollTo({ top: 0, behavior });
    return;
  }
  const card = document.querySelector("#questionScreen .q-card") ||
               document.getElementById("questionScreen");
  if (card && card.scrollIntoView) card.scrollIntoView({ block: "start", behavior });
}

function setMode(mode, restoring) {
  if (!booted) return;
  if (!restoring && mode === "study" && state.mode !== "study" &&
      Object.keys(state.answers).length > 0 &&
      typeof confirm === "function" && !confirm(T.study_switch_confirm)) {
    return;
  }
  state.mode = mode;
  document.getElementById("modeStudy").classList.toggle("active", mode === "study");
  document.getElementById("modeExam").classList.toggle("active", mode === "exam");
  document.getElementById("modeStudy").setAttribute("aria-pressed", String(mode === "study"));
  document.getElementById("modeExam").setAttribute("aria-pressed", String(mode === "exam"));
  updateModeHint();
  save();
  renderQuestion(state.current);
  updateSidebar();
  if (typeof syncTimer === "function") syncTimer();
}

function updateModeHint() {
  const hint = document.getElementById("modeHint");
  if (!hint) return;
  hint.textContent = (state.mode === "study" ? T.mode_hint_study : T.mode_hint_exam) +
    (persistenceUnavailable ? " Progress could not be saved on this device." : "");
}

// ---- new draw ------------------------------------------------------------
// Drawing a different set is available at all times: the header button, the
// length toggle, and the summary's restart all end in restart(). The first
// two run while an attempt may be in progress, so they share one guard that
// asks before discarding it. The summary's button stays unguarded, as it
// always was: that attempt is already finished and scored.
function confirmDiscard() {
  return Object.keys(state.answers).length === 0 ||
    typeof confirm !== "function" || confirm(T.new_draw_confirm);
}

function newDraw() {
  if (!booted) return;
  if (confirmDiscard()) restart();
}

// ---- attempt length ------------------------------------------------------
// "full" mirrors the real exam's draw; "quick" is a short drill for a spare
// twenty minutes. Switching lengths redraws, so a started attempt asks first.
// Length is meaningless while a domain is focused (the drill holds the whole
// domain bank), so the toggle is disabled there and this is unreachable.
function setLength(length) {
  if (!booted) return;
  if (state.focus !== "all") return;
  if (length === state.length) return;
  if (!confirmDiscard()) return;
  state.length = length;
  restart();
}

function updateLengthUI() {
  [["lengthFull", "full", T.length_full], ["lengthQuick", "quick", T.length_quick]]
    .forEach(([id, len, label]) => {
      const btn = document.getElementById(id);
      // The toggle labels always describe the full draw, even mid-drill.
      btn.textContent = label.replace("{n}", examSize(len, "all"));
      btn.classList.toggle("active", state.length === len);
      btn.setAttribute("aria-pressed", String(state.length === len));
      btn.disabled = state.focus !== "all";
    });
  // The weak-spot drill reads its size off the order in play, not off a
  // recomputed draw: answering during the drill adds misses, and the strip
  // must keep describing the attempt the candidate is actually taking.
  const note = state.focus === "misses"
    ? T.misses_note.replace("{n}", state.order.length)
    : (state.focus === "report"
        ? T.report_note.replace("{n}", examSize())
        : (state.focus !== "all"
            ? T.focus_note.replace("{n}", examSize()).replace("{d}", state.focus)
            : (state.length === "quick" ? T.draw_note_quick : T.draw_note_full)
                .replace("{n}", examSize())
                .replace("{bank}", QUESTIONS.length)));
  document.getElementById("drawNoteSheet").innerHTML = note;
  // On a phone the strip shows only for a drill, where it names the scope.
  document.getElementById("drawNote").classList.toggle("scoped", state.focus !== "all");
  document.getElementById("drawNote").innerHTML =
    "<span class='dn-icon'>&#10227;</span>" + note +
    (state.focus === "misses"
      ? "<button type='button' class='dn-action' onclick='clearMisses()'>" +
        esc(T.misses_clear) + "</button>"
      : "");
  updateFocusUI();
}

// ---- domain focus ----------------------------------------------------------
// Scoping an attempt to one domain drills its whole bank: every question in
// the domain, shuffled. Switching scope redraws, so a started attempt asks
// first, through the same guard a new draw uses.
function setFocus(focus) {
  if (!booted) return;
  if (String(focus) === String(state.focus)) return;
  if (focus === "misses" && missedIds().length === 0) return;
  if (focus === "report" && !reportScores()) return;
  if (!confirmDiscard()) { updateFocusUI(); return; }
  state.focus = focus;
  state.reportSignature = focus === "report" ? reportScoreSignature() : null;
  restart();
}

// ---- weak-spot drill -------------------------------------------------------
// Only the questions this candidate has answered wrong before, most-missed
// first. It is a scope like the domain drill, so it goes through setFocus and
// inherits the discard guard, the disabled length toggle and the raw scoring.
function toggleMisses() {
  setFocus(state.focus === "misses" ? "all" : "misses");
}

function updateMissesUI() {
  const btn = document.getElementById("missesBtn");
  if (!btn) return;
  const n = missedIds().length;
  btn.textContent = n ? T.misses_btn.replace("{n}", n) : T.misses_empty;
  btn.disabled = n === 0 && state.focus !== "misses";
  btn.classList.toggle("active", state.focus === "misses");
  btn.setAttribute("aria-pressed", String(state.focus === "misses"));
}

// Clearing the weak-spot record also ends the attempt in progress: a drill
// scoped to misses that no longer exist is not an attempt anyone can finish.
function clearMisses() {
  if (typeof confirm === "function" && !confirm(T.misses_clear_confirm)) return;
  clearProgress();
}

function clearProgress() {
  const cleared = removeStored("local", MISS_KEY) && removeStored("local", STORE_KEY) &&
    removeStored("session", MISS_KEY) && removeStored("session", STORE_KEY);
  if (!cleared) {
    persistenceUnavailable = true;
    updateModeHint();
  }
  state.answers = {};
  state.graded = {};
  state.current = 0;
  state.focus = "all";
  state.reportSignature = null;
  restart();
}

function fillDomainOptions(sel) {
  if (!sel) return;
  sel.innerHTML = "";
  const all = document.createElement("option");
  all.value = "all";
  all.textContent = T.focus_all;
  sel.appendChild(all);
  if (reportScores()) {
    const report = document.createElement("option");
    report.value = "report";
    report.textContent = T.focus_report;
    sel.appendChild(report);
  }
  Object.keys(DOMAINS).sort((a, b) => a - b).forEach(d => {
    const opt = document.createElement("option");
    opt.value = d;
    opt.textContent = T.domain + " " + d + " · " + DOMAINS[d].name;
    sel.appendChild(opt);
  });
}

function buildFocusOptions() {
  fillDomainOptions(document.getElementById("focusSelect"));
  fillBrowseOptions(document.getElementById("browseDomain"));
}

function groupKey(q) { return GROUPS ? String(q.group || "") : String(q.domain); }
function groupLabel(key) {
  if (GROUPS) return GROUPS[key] || key;
  const dm = DOMAINS[key] || {};
  return T.domain + " " + key + (dm.name ? " · " + dm.name : "");
}
function groupKeys() {
  if (GROUPS) return Object.keys(GROUPS).sort();
  return Object.keys(DOMAINS).sort((a, b) => a - b);
}

function fillBrowseOptions(sel) {
  if (!sel) return;
  sel.innerHTML = "";
  const all = document.createElement("option");
  all.value = "all";
  all.textContent = GROUPS ? T.browse_all : T.focus_all;
  sel.appendChild(all);
  groupKeys().forEach(k => {
    const opt = document.createElement("option");
    opt.value = k;
    opt.textContent = groupLabel(k);
    sel.appendChild(opt);
  });
}

function updateFocusUI() {
  updateMissesUI();
  const sel = document.getElementById("focusSelect");
  if (!sel) return;
  // Weak-spot and score-report drills are not domains, so the selector has no
  // domain value to show while either focused attempt is active.
  sel.disabled = state.focus === "misses";
  sel.value = state.focus === "misses" ? "all" : String(state.focus);
}

// ---- browse the bank -------------------------------------------------------
// Every question in the bank, filtered by domain and free text, each one
// expandable to its full answer key. Built for ~500 items on a phone: the
// index is computed once, a filter paints one <summary> row per match, and an
// item's options and explanations are rendered only when it is opened.
let BROWSE_INDEX = null;

function browseIndex() {
  if (BROWSE_INDEX) return BROWSE_INDEX;
  // Items that share a stem are imported as a cluster. Counting the cluster up
  // front is what lets each row say which variant of the scenario it is, so a
  // reader who meets the same setup three times knows why.
  const size = {}, seen = {};
  QUESTIONS.forEach(q => { if (q.cluster) size[q.cluster] = (size[q.cluster] || 0) + 1; });
  const ordered = QUESTIONS.slice().sort((a, b) =>
    (GROUPS ? groupKey(a).localeCompare(groupKey(b)) : Number(a.domain) - Number(b.domain)) ||
    String(a.task_id || "").localeCompare(String(b.task_id || ""), undefined, { numeric: true }) ||
    String(a.id).localeCompare(String(b.id), undefined, { numeric: true }));
  BROWSE_INDEX = ordered.map((q, idx) => {
    // Rows are numbered in bank order, not filter order, so "#42" names the
    // same question whatever the reader has typed or scoped to. Typing "#42"
    // in the search box finds it.
    const n = idx + 1;
    // `task_id` is the blueprint subdomain ("3.2"), so typing it finds every
    // item on that objective. The objective *text* is deliberately left out:
    // every item in a domain repeats it, so it would match half the bank on a
    // common word and drown the question the reader was actually looking for.
    const hay = [q.id, q.task_id, q.situation, q.question]
      .concat(q.options.map(o => o.text))
      .concat(q.options.map(o => o.explanation))
      .filter(Boolean).join(" ").toLowerCase();
    const cn = q.cluster ? size[q.cluster] : 0;
    const ci = q.cluster ? (seen[q.cluster] = (seen[q.cluster] || 0) + 1) : 0;
    return { q: q, n: n, hay: hay, ci: ci, cn: cn };
  });
  return BROWSE_INDEX;
}

// Pure, so the filter can be checked without a DOM. Every whitespace-separated
// term must appear somewhere in the item — question, options or explanations.
// A "#42" term names one row exactly, so it does not also surface #420-#429.
function filteredBank(domain, query) {
  if (domain === undefined) domain = state.browse.domain;
  if (query === undefined) query = state.browse.q;
  const terms = String(query || "").toLowerCase().split(/\s+/).filter(Boolean);
  return browseIndex().filter(r =>
    (String(domain) === "all" || groupKey(r.q) === String(domain)) &&
    terms.every(t => /^#\d+$/.test(t) ? String(r.n) === t.slice(1) : r.hay.indexOf(t) >= 0));
}

function browseRowHtml(r) {
  const q = r.q;
  const tags =
    (r.cn > 1
      ? "<span class='br-tag cluster'>" +
        esc(T.cluster_note.replace("{i}", r.ci).replace("{n}", r.cn)) + "</span>" : "");
  // The situation is what tells one row from the next; the ask ("Which
  // approach is most effective?") repeats across the bank, so it is demoted to
  // a subline when a situation exists.
  const lead = q.situation
    ? md(q.situation) + "<span class='br-ask'>" + md(q.question) + "</span>"
    : md(q.question);
  return "<details class='br-item' data-id='" + esc(q.id) + "'>" +
    "<summary class='br-head'>" +
      "<span class='br-id'>#" + r.n + "</span>" +
      "<span class='br-stem'>" + lead + "</span>" +
      "<span class='br-tags'>" + tags + "</span>" +
    "</summary><div class='br-body'></div></details>";
}

// The expensive half: options, correctness marks and every explanation. Kept
// out of the list render so the cost is paid per opened item, not per bank.
function browseBody(id) {
  const q = qById(id);
  if (!q) return "";
  const opts = q.options.map(o =>
    "<div class='br-opt" + (o.correct ? " is-correct" : "") + "'>" +
      "<span class='opt-letter'>" + esc(o.letter) + "</span>" +
      "<span><span class='br-opt-text'>" + md(o.text) +
        (o.correct ? " <span class='wi-correct-tag'>&#10003; " + T.correct + "</span>" : "") +
      "</span>" +
      (o.explanation ? "<div class='br-opt-expl'>" + md(o.explanation) + "</div>" : "") +
      "</span></div>").join("");
  // The head already shows the full situation, so the body starts at the options.
  return (isMulti(q) ? "<div class='q-select'>" + T.select_n.replace("{n}", selectCount(q)) + "</div>" : "") +
    opts;
}

function renderBrowse() {
  const rows = filteredBank();
  const count = document.getElementById("browseCount");
  if (count) {
    count.textContent = T.browse_count.replace("{n}", rows.length)
                                      .replace("{bank}", QUESTIONS.length);
  }
  const list = document.getElementById("browseList");
  if (!list) return;
  list.innerHTML = rows.length
    ? groupedBrowseHtml(rows)
    : "<p class='br-empty'>" + esc(T.browse_none) + "</p>";
  renderToc();
}

// ---- bank navigation ------------------------------------------------------
// The table of contents lists every group and subdomain in the bank with its
// item count, whatever the current filter, so it doubles as a map of coverage.
function tocEntries() {
  const groups = {};
  browseIndex().forEach(r => {
    const g = groupKey(r.q);
    const entry = groups[g] = groups[g] || { key: g, n: 0, subs: {} };
    entry.n += 1;
    if (r.q.task_id) {
      const s = entry.subs[r.q.task_id] = entry.subs[r.q.task_id] ||
        { id: r.q.task_id, name: r.q.objective || "", n: 0 };
      s.n += 1;
    }
  });
  return Object.keys(groups).map(k => groups[k]);
}

function renderToc() {
  const toc = document.getElementById("bankToc");
  if (!toc) return;
  const cur = state.browse;
  toc.innerHTML = tocEntries().map(g =>
    "<button type='button' class='toc-group" + (String(cur.domain) === g.key ? " active" : "") +
      "' onclick=\"closeSheet(); gotoGroup('" + esc(g.key) + "')\">" + esc(groupLabel(g.key)) + "</button>" +
    Object.keys(g.subs).sort((a, b) => a.localeCompare(b, undefined, { numeric: true })).map(id => {
      const s = g.subs[id];
      return "<a class='toc-sub" + (cur.sub === id ? " active" : "") + "' id='toc-" + esc(id) + "' href='#" + esc(id) +
        "' onclick=\"closeSheet(); gotoSub('" + esc(id) + "'); return false;\" title='" + esc(s.name) + "'>" +
        "<span class='toc-id'>" + esc(id) + "</span><span>" + esc(s.name) + "</span>" +
        "<span class='toc-n'>" + s.n + "</span></a>";
    }).join("")).join("");
}

function setHash(h) {
  if (typeof history !== "undefined" && history.replaceState) {
    try { history.replaceState(null, "", h ? "#" + h : location.pathname + location.search); } catch (e) {}
  }
}

// A group link scopes the list to that group; a subdomain link scopes to its
// group and scrolls to its heading. Either is a shareable URL: #A or #1.5.
function gotoGroup(key) {
  state.browse.sub = null;
  setBrowseDomain(key);
  setHash(key === "all" ? "" : key);
  // The list was rebuilt under the reader; start them at its head.
  const list = document.getElementById("browseList");
  const pane = list && list.closest ? list.closest(".content") : null;
  if (pane && list.getBoundingClientRect) {
    if (paneScrolls(pane)) pane.scrollTop = 0;
    else if (list.getBoundingClientRect().top < 0) {
      window.scrollTo(0, list.getBoundingClientRect().top + window.scrollY - 16);
    }
  }
}

function paneScrolls(pane) { return pane.scrollHeight > pane.clientHeight + 4; }

function gotoSub(id) {
  const owner = browseIndex().find(r => r.q.task_id === id);
  if (!owner) return;
  state.browse.sub = id;
  setBrowseDomain(groupKey(owner.q));
  setHash(id);
  // Scroll the list pane itself: the sticky group heading sits at its top,
  // so the subheading needs to land just below it, not under it.
  const h = document.getElementById("s-" + id);
  const pane = h && h.closest ? h.closest(".content") : null;
  if (h && pane && h.getBoundingClientRect) {
    if (paneScrolls(pane)) {
      const top = h.getBoundingClientRect().top - pane.getBoundingClientRect().top + pane.scrollTop;
      pane.scrollTop = Math.max(0, top - 88);
    } else {
      // Phone layout: the document scrolls. Clear the sticky group heading.
      window.scrollTo(0, Math.max(0, h.getBoundingClientRect().top + window.scrollY - 56));
    }
  }
  const active = document.getElementById("toc-" + id);
  if (active && typeof active.scrollIntoView === "function") active.scrollIntoView({ block: "nearest" });
}

function applyHash() {
  if (typeof location === "undefined") return;
  const h = decodeURIComponent((location.hash || "").slice(1));
  if (!h) return;
  if (groupKeys().indexOf(h) >= 0) gotoGroup(h);
  else gotoSub(h);
}

// Domain heading, then one subheading per blueprint subdomain (task_id) for
// banks that carry them. Order is bank order, which is already domain-sorted.
function groupedBrowseHtml(rows) {
  const out = [];
  let dom = null, sub = null;
  rows.forEach(r => {
    const q = r.q;
    if (groupKey(q) !== dom) {
      dom = groupKey(q); sub = null;
      out.push("<h2 class='br-group' id='g-" + esc(dom) + "'>" + esc(groupLabel(dom)) + "</h2>");
    }
    if (q.task_id && q.task_id !== sub) {
      sub = q.task_id;
      const n = rows.filter(x => x.q.task_id === sub && groupKey(x.q) === dom).length;
      out.push("<h3 class='br-sub' id='s-" + esc(sub) + "'><span class='br-id'>" + esc(sub) + "</span>" +
               (q.objective ? "<span>" + esc(q.objective) + "</span>" : "") +
               "<span class='br-n'>" + n + "</span>" +
               "<a class='br-anchor' href='#" + esc(sub) + "' title='" + esc(T.bank_link) + "'>#</a></h3>");
    }
    out.push(browseRowHtml(r));
  });
  return out.join("");
}

// One delegated listener for the whole list, so 500 rows cost 500 strings and
// no handlers. `toggle` does not bubble, hence the capture phase.
function wireBrowse() {
  const list = document.getElementById("browseList");
  if (!list || list.__wired || typeof list.addEventListener !== "function") return;
  list.__wired = true;
  list.addEventListener("toggle", ev => {
    const d = ev.target;
    if (!d || !d.open || !d.getAttribute) return;
    const body = d.lastElementChild;
    if (body && !body.innerHTML) body.innerHTML = browseBody(d.getAttribute("data-id"));
  }, true);
}

function setBrowseDomain(d) {
  state.browse.domain = d;
  const sel = document.getElementById("browseDomain");
  if (sel) sel.value = d;
  renderBrowse();
}

// The search box repaints the list, so it waits for a pause in typing. On a
// phone that is the difference between a smooth field and a stuttering one.
let browseTimer = null;
function onBrowseSearch(v) {
  state.browse.q = v;
  if (typeof setTimeout !== "function") { renderBrowse(); return; }
  if (browseTimer) clearTimeout(browseTimer);
  browseTimer = setTimeout(renderBrowse, 120);
}

function toggleBrowse() {
  const screen = document.getElementById("browseScreen");
  if (screen && screen.classList.contains("active")) { goto(state.current); return; }
  showScreen("browseScreen");
  wireBrowse();
  renderBrowse();
}

// ---- summary -------------------------------------------------------------
function showSummary(skipConfirm) {
  // Finishing is irreversible: it scores every blank as incorrect and writes
  // the misses to the weak-spot record. Name that cost before doing it.
  if (!skipConfirm) {
    const qs = orderedQuestions();
    const blank = qs.filter(q => !hasAnswer(q, state.answers[q.id])).length;
    if (blank > 0 && typeof confirm === "function" &&
        !confirm(T.finish_confirm.replace("{n}", blank))) return;
  }
  showScreen("summaryScreen");
  if (timerHandle !== null) { clearInterval(timerHandle); timerHandle = null; }
  timerAnchor = null;
  setFinishHidden(true);

  // Every question counts toward completion and review. Only the scored
  // subset contributes to the verdict, score cards and domain breakdown.
  const active = orderedQuestions();
  const review = tallyAttempt(active, state.answers);
  const tally = state.unscored.length
    ? tallyAttempt(active.filter(q => !state.unscored.includes(q.id)), state.answers)
    : review;
  // Scoring is the grading a candidate sees in exam mode, so the weak-spot
  // record is written here. noteResult() skips anything study mode already
  // counted, so finishing after answering cannot double-count an item.
  active.forEach(q => noteResult(q, state.answers[q.id]));
  save();
  updateMissesUI();
  const total = tally.total, correct = tally.correct;
  const wrong = tally.wrong, unanswered = tally.unanswered;
  const domStat = tally.domStat, wrongByDomain = review.wrongByDomain;
  const completion = T.answered_of.replace("{a}", review.answered).replace("{t}", review.total);
  const scoringNote = state.unscored.length
    ? " " + T.unscored_note.replace("{n}", state.unscored.length).replace("{s}", total)
    : "";

  const pct = total ? Math.round(correct / total * 100) : 0;
  const score = total ? Math.round(correct / total * 1000) : 0; // scaled to 1000
  const passed = score >= PASS_SCORE;
  // A domain drill covers one domain only, so the 100–1000 scaled score and
  // its pass/fail verdict would mislead: the summary reports the raw domain
  // result instead, with the same review pane below.
  const drilling = state.focus !== "all";
  const weak = state.focus === "misses";

  // What this attempt was scoped to, in the scope's own words — the sentence
  // is repeated under the score and again at the foot of the review pane.
  const scopeNote = weak
    ? T.misses_note.replace("{n}", total)
    : (state.focus === "report"
        ? T.report_note.replace("{n}", total)
        : T.focus_note.replace("{n}", total).replace("{d}", state.focus));

  let domainScoresHtml = "";
  Object.keys(domStat).sort((a, b) => a - b).forEach(d => {
    const s = domStat[d], dm = DOMAINS[d];
    const dpct = s.total ? Math.round(s.correct / s.total * 100) : 0;
    const barCls = dpct >= PASS_PCT ? "" : (dpct >= 50 ? "low" : "bad");
    domainScoresHtml +=
      "<div class='ds-row'>" +
        "<div class='ds-name'>" + T.domain + " " + d + " · " + esc(dm.name) +
          " <small>(" + dm.weight + "% " + T.weight + ")</small></div>" +
        "<div class='ds-bar'><div class='" + barCls + "' style='width:" + dpct + "%'></div></div>" +
        "<div class='ds-pct'>" + s.correct + "/" + s.total + " · " + dpct + "%</div>" +
      "</div>";
  });

  let wrongGroupsHtml = "";
  Object.keys(wrongByDomain).sort((a, b) => a - b).forEach(d => {
    const items = wrongByDomain[d], dm = DOMAINS[d];
    const rows = items.map(item => {
      // Both shapes resolve to a list of letters, so a multi item shows every
      // letter it needed and every letter the candidate actually picked.
      const optText = letters => letters
        .map(L => { const o = item.q.options.find(x => x.letter === L); return o ? md(o.text) : ""; })
        .filter(Boolean).join("<br>");
      const chosenLetters = asLetters(item.chosen);
      const correctLetters = asLetters(item.q.correct);
      // One block per correct letter. Joining them into a single paragraph left
      // the reader unable to tell which rationale explained which letter.
      const expl = correctLetters.map(L => {
        const o = item.q.options.find(x => x.letter === L);
        return (o && o.explanation)
          ? "<div class='wi-expl'><strong>" + T.why + " " + L + ":</strong> " + md(o.explanation) + "</div>"
          : "";
      }).join("");
      // Nothing picked reads as "Not answered" rather than an empty dash; a
      // half-picked multi item shows its letters and says it is incomplete.
      const yours = chosenLetters.length
        ? "<span class='wi-wrong-tag'>" + letterLabel(chosenLetters) + "</span>" +
          (item.verdict === "incomplete"
            ? " <span class='wi-wrong-tag'>(" + T.incomplete_answer + ")</span>" : "") +
          " — " + optText(chosenLetters)
        : "<span class='wi-wrong-tag'>" + T.not_answered + "</span>";
      return "<div class='wrong-item'>" +
        "<div class='wi-n'>" + esc(item.q.id).toUpperCase() +
          (state.unscored.includes(item.q.id) ? "<br>" + T.unscored : "") + "</div>" +
        "<div class='wi-q'>" +
          (item.q.situation ? "<div class='wi-situation'>" + md(item.q.situation) + "</div>" : "") +
          "<div class='wi-prompt'>" + md(item.q.question) + "</div>" +
          "<div class='wi-ans'>" + T.your_answer + ": " + yours + "<br>" +
            T.correct + ": <span class='wi-correct-tag'>" + letterLabel(correctLetters) + "</span> — " +
            optText(correctLetters) + "</div>" + expl +
        "</div></div>";
    }).join("");
    wrongGroupsHtml += "<div class='group-block'><div class='group-title'>" +
      T.domain + " " + d + " · " + esc(dm.name) +
      "<span class='group-badge'>" + items.length + " " + T.incorrect + "</span></div>" + rows + "</div>";
  });

  const unansweredNote = unanswered > 0
    ? "<p style='color:#e53e3e;font-size:14px;margin-bottom:18px;font-weight:600;'>" +
      T.unanswered.replace("{n}", unanswered) + "</p>" : "";

  // Raw-only head for a drill; the scaled head for a full draw.
  const headHtml = drilling
    ? "<div class='score-grid'>" +
        "<div class='score-card total'><div class='big'>" + correct + "/" + total + "</div>" +
          "<div class='label'>" +
            (weak ? T.misses_score : (state.focus === "report" ? T.report_score : T.drill_score.replace("{d}", state.focus))) +
            " · " + pct + "%</div></div>" +
        "<div class='score-card correct-c'><div class='big'>" + correct + "</div>" +
          "<div class='label'>" + T.correct + "</div></div>" +
        "<div class='score-card wrong-c'><div class='big'>" + (wrong + unanswered) + "</div>" +
          "<div class='label'>" + T.incorrect + "</div></div>" +
      "</div>" +
      "<p class='threshold-note'>" + scopeNote + "</p>"
    : "<div class='verdict " + (passed ? "pass" : "fail") + "'>" + (passed ? T.pass : T.fail) + "</div>" +
      unansweredNote +
      "<div class='score-grid'>" +
        "<div class='score-card total'><div class='big'>" + score +
          "<span style='font-size:18px;color:#a0aec0;font-weight:700;'>/1000</span></div>" +
          "<div class='label'>" + T.score + "</div></div>" +
        "<div class='score-card correct-c'><div class='big'>" + correct + "</div><div class='label'>" + T.correct + "</div></div>" +
        "<div class='score-card wrong-c'><div class='big'>" + (wrong + unanswered) + "</div><div class='label'>" + T.incorrect + "</div></div>" +
      "</div>" +
      "<p class='threshold-note'>" +
        (state.length === "quick" ? T.threshold_note_quick : T.threshold_note)
          .replace("{p}", PASS_SCORE) + " " + T.practice_note + "</p>";

  // In a drill the unanswered warning still matters, so it comes back below
  // the head: the raw branch above skips it, prepending it here keeps both
  // heads honest without duplicating it in the full-draw branch.
  const drillUnanswered = (drilling && unanswered > 0) ? unansweredNote : "";

  document.getElementById("summaryContent").innerHTML =
    "<button type='button' class='summary-back' onclick='backToAnswers()'>" +
      T.back_to_answers + "</button>" +
    "<h1>" + T.complete + "</h1>" +
    "<p class='summary-subtitle'>" + completion + scoringNote + "</p>" +
    headHtml + drillUnanswered +
    "<div class='section-title'>" + T.by_domain + "</div>" +
    "<div class='domain-scores'>" + domainScoresHtml + "</div>" +
    ((review.wrong + review.unanswered) > 0
      ? "<div class='section-title'>" + T.review_wrong + "</div>" + wrongGroupsHtml
      : "<p style='color:#38a169;font-weight:700;font-size:17px;'>" + T.all_correct + "</p>") +
    "<div class='rotate-note'><span class='dn-icon'>&#10227;</span>" +
      (drilling ? scopeNote
                : T.summary_rotate.replace("{n}", review.total).replace("{bank}", QUESTIONS.length)) + "</div>" +
    "<button type='button' class='restart-btn' onclick='restart()'>" + T.restart + "</button>";
  // The summary replaces the screen without moving focus, so the verdict has
  // to be spoken and the heading has to be reachable.
  if (typeof announce === "function") {
    announce(T.complete + " " + completion + scoringNote);
  }
  // The render harness stubs document with getElementById only, so feature-test
  // the method rather than the object.
  const heading = typeof document !== "undefined" &&
    typeof document.querySelector === "function" &&
    document.querySelector("#summaryContent h1");
  if (heading) { heading.tabIndex = -1; heading.focus({ preventScroll: true }); }
}

// ---- exam timer ----------------------------------------------------------
// The draw note promises a 120-minute full-length run, so exam mode shows the
// clock that claim implies. It counts elapsed time rather than down: the goal
// is pacing awareness, and a study tool has no business locking anyone out.
// Elapsed seconds ride along in the saved attempt, so a reload resumes it.
let timerHandle = null;
let timerAnchor = null;

function formatElapsed(totalSeconds) {
  const m = Math.floor(totalSeconds / 60), sec = totalSeconds % 60;
  return m + ":" + String(sec).padStart(2, "0");
}

function timedExam() {
  return state.mode === "exam" && state.length === "full" && state.focus === "all";
}

function renderTimer() {
  if (typeof document === "undefined") return;
  const el = document.getElementById("examTimer");
  if (!el) return;
  const running = timedExam();
  el.hidden = !running;
  if (!running) return;
  el.textContent = T.time_label + " " + formatElapsed(state.elapsed) + " / " +
    EXAM_MINUTES + ":00";
  el.classList.toggle("over", state.elapsed >= EXAM_MINUTES * 60);
}

function tickTimer() {
  const now = Date.now();
  if (timerAnchor !== null) {
    state.elapsed += Math.round((now - timerAnchor) / 1000);
    save();
  }
  timerAnchor = now;
  renderTimer();
}

function syncTimer() {
  if (typeof setInterval !== "function") return;
  if (timerHandle !== null) { clearInterval(timerHandle); timerHandle = null; }
  timerAnchor = null;
  if (timedExam()) {
    timerAnchor = Date.now();
    timerHandle = setInterval(tickTimer, 1000);
  }
  renderTimer();
}

// The attempt changes state without moving focus or navigating, so assistive
// tech had no way to learn that an answer registered or that a score existed.
function announce(message) {
  if (typeof document === "undefined") return;
  const el = document.getElementById("liveStatus");
  if (!el) return;
  el.textContent = "";
  setTimeout(() => { el.textContent = message; }, 40);
}

function setFinishHidden(hidden) {
  ["finishBtn", "finishBtnSheet"].forEach(id => {
    const btn = document.getElementById(id);
    if (btn) btn.hidden = hidden;
  });
}

function backToAnswers() {
  goto(state.current);
}

function restart(persist = true) {
  if (state.focus === "report") state.length = "full";
  state.answers = {};
  state.elapsed = 0;
  // A fresh attempt has graded nothing yet, so every item in it can record a
  // miss again — that is what makes a repeated mistake count twice.
  state.graded = {};
  state.current = 0;
  state.order = shuffleOrder();
  if (!state.order.length && state.focus !== "all") {
    state.focus = "all";
    state.order = shuffleOrder();
  }
  // A storage event in a second tab must not overwrite the original tab's
  // new attempt or recreate one it just cleared.
  if (persist) save();
  setFinishHidden(false);
  updateLengthUI();
  buildSidebar();
  showScreen("questionScreen");
  renderQuestion(0);
  updateSidebar();
  // From the summary the clock is stopped; a fresh attempt starts it again.
  syncTimer();
}

// ---- phone sheets ----------------------------------------------------------
// Below 760px the options row, the question navigator and the bank's table of
// contents each become a bottom sheet: modal, dismissed by the backdrop, the
// close button or Escape, and handing focus back to the control that opened it.
const PHONE_QUERY = "(max-width: 760px)";
let openSheetEl = null, sheetTrigger = null, sheetInerted = [];

function isPhone() {
  return typeof matchMedia === "function" && matchMedia(PHONE_QUERY).matches;
}

function openSheet(id, trigger) {
  const sheet = document.getElementById(id);
  if (!sheet || !isPhone()) return;
  closeSheet(true);
  openSheetEl = sheet;
  sheetTrigger = trigger || null;
  sheet.setAttribute("role", "dialog");
  sheet.setAttribute("aria-modal", "true");
  sheet.classList.add("open");
  document.body.classList.add("sheet-open");
  document.getElementById("sheetBackdrop").hidden = false;
  if (sheetTrigger) sheetTrigger.setAttribute("aria-expanded", "true");
  // Everything outside the sheet's own ancestry goes inert, so neither touch
  // nor a screen reader's swipe can wander behind the backdrop.
  sheetInerted = [];
  for (let node = sheet; node && node !== document.body; node = node.parentElement) {
    Array.from(node.parentElement.children).forEach(sib => {
      if (sib === node || sib.id === "sheetBackdrop" || sib.inert || sib.tagName === "SCRIPT") return;
      sib.inert = true;
      sheetInerted.push(sib);
    });
  }
  // The navigator lands on the current question, centred in its grid.
  const target = sheet.querySelector(".q-btn.active") ||
                 sheet.querySelector(".toc-sub.active, .toc-group.active") ||
                 sheet.querySelector(".sheet-close");
  if (target) {
    target.focus({ preventScroll: true });
    // Scroll only the sheet's own list: scrollIntoView would also move the
    // page behind the backdrop.
    const box = target.closest(".sidebar-scroll");
    if (box) box.scrollTop = target.offsetTop - box.offsetTop - (box.clientHeight - target.offsetHeight) / 2;
  }
}

function closeSheet(silent) {
  if (!openSheetEl) return;
  const sheet = openSheetEl;
  openSheetEl = null;
  sheet.classList.remove("open");
  sheet.removeAttribute("role");
  sheet.removeAttribute("aria-modal");
  document.body.classList.remove("sheet-open");
  document.getElementById("sheetBackdrop").hidden = true;
  sheetInerted.forEach(el => { el.inert = false; });
  sheetInerted = [];
  if (sheetTrigger) {
    sheetTrigger.setAttribute("aria-expanded", "false");
    if (!silent) sheetTrigger.focus({ preventScroll: true });
  }
  sheetTrigger = null;
}

function wireSheets() {
  if (typeof document.addEventListener !== "function") return;
  document.addEventListener("keydown", ev => {
    if (ev.key === "Escape" && openSheetEl) { ev.preventDefault(); closeSheet(); }
  });
  // Rotating to a wide layout puts the sheet's contents back in place.
  const mq = matchMedia(PHONE_QUERY);
  const onChange = () => { if (!mq.matches) closeSheet(true); };
  if (mq.addEventListener) mq.addEventListener("change", onChange);
}

// Swipe left for the next question, right for the previous one. A swipe must
// be quick, clearly horizontal and start away from the screen edges, which
// belong to the browser's own back and forward gestures. Selecting text is
// never a swipe.
function wireSwipe() {
  const pane = document.querySelector(".content");
  if (!pane) return;
  let sx = 0, sy = 0, st = 0, tracking = false;
  pane.addEventListener("touchstart", ev => {
    tracking = false;
    if (ev.touches.length !== 1 || openSheetEl) return;
    if (!document.getElementById("questionScreen").classList.contains("active")) return;
    const t = ev.touches[0];
    if (t.clientX < 24 || t.clientX > window.innerWidth - 24) return;
    sx = t.clientX; sy = t.clientY; st = Date.now(); tracking = true;
  }, { passive: true });
  pane.addEventListener("touchend", ev => {
    if (!tracking) return;
    tracking = false;
    const t = ev.changedTouches[0];
    const dx = t.clientX - sx, dy = t.clientY - sy;
    if (Date.now() - st > 600 || Math.abs(dx) < 60 || Math.abs(dx) < Math.abs(dy) * 2) return;
    if (window.getSelection && String(window.getSelection())) return;
    navigate(dx < 0 ? 1 : -1);
  }, { passive: true });
}

// ---- init ----------------------------------------------------------------
function init() {
  if (!BANK_ONLY && TARGETED_MODE && !reportScores()) {
    document.getElementById("qCard").innerHTML =
      "<p role='status'>" + esc(T.report_missing) + " " +
      "<a href='../score-report.html'>" + esc(T.report_upload) + "</a></p>";
    return;
  }
  if (typeof window !== "undefined" && window.addEventListener) {
    window.addEventListener("storage", onReportStorageChange);
  }
  // The test harnesses' stub document has no querySelector; a browser does.
  if (typeof document.querySelector === "function") {
    wireSheets();
    if (!BANK_ONLY) wireSwipe();
  }
  if (BANK_ONLY) {
    fillBrowseOptions(document.getElementById("browseDomain"));
    showScreen("browseScreen");
    wireBrowse();
    renderBrowse();
    applyHash();
    if (typeof window !== "undefined" && window.addEventListener) {
      window.addEventListener("hashchange", applyHash);
    }
    return;
  }
  buildFocusOptions();
  const saved = load();
  if (saved) {
    state.answers = saved.answers || {};
    state.order = saved.order;
    state.unscored = saved.unscored;
    state.mode = saved.mode || "study";
    // load() normalized the length, so a pre-quick payload restores as "full".
    state.length = saved.length;
    // Same for the focus: a pre-drill payload restores as the full draw.
    state.focus = saved.focus;
    state.reportSignature = saved.reportSignature || null;
    state.graded = saved.graded || {};
    state.elapsed = saved.elapsed || 0;
    state.current = Math.min(saved.current || 0, state.order.length - 1);
  } else {
    if (reportScores()) {
      state.focus = "report";
      state.reportSignature = reportScoreSignature();
    }
    state.order = shuffleOrder();
  }
  booted = true;
  setMode(state.mode, true);
  syncTimer();
  updateLengthUI();
  buildSidebar();
  renderQuestion(state.current);
  updateSidebar();
}

// ---- boot ----------------------------------------------------------------
// The shell paints its skeleton from markup, then the bank arrives on its own
// request and init() replaces the skeleton with the first question. The skeleton
// sits inside the node that first render overwrites, so a successful boot needs
// no teardown; a failed one has to say so rather than leave the page waiting.
function bankFailed() {
  const target = document.getElementById(BANK_ONLY ? "browseList" : "qCard");
  if (target) target.innerHTML = '<p class="bank-error" role="status">' + esc(T.load_failed) + "</p>";
}

// No fetch means no browser: the test harnesses install the bank themselves and
// call init() directly, which is also what a page does once the fetch resolves.
if (typeof fetch === "function") {
  fetch(BANK_URL)
    .then(res => {
      if (!res.ok) throw new Error("bank request failed: " + res.status);
      return res.text();
    })
    .then(text => installBank(JSON.parse(text)))
    // Only a failed download or a malformed bank is a load failure. An error
    // inside init() is a bug, so it surfaces as one instead of as "failed to load".
    .then(init, err => {
      console.error(err);
      bankFailed();
    });
}
"""


# Import bookkeeping stays in the bank file; the page only needs what it renders.
_INTERNAL_FIELDS = ("source", "source_url", "fingerprint", "stem_note")


def _public(q):
    return {k: v for k, v in q.items() if k not in _INTERNAL_FIELDS}


def _payload(obj):
    """JSON for embedding in an inline <script> block.

    "<" becomes an escape so authored text holding "</script>" cannot close the
    block early, and U+2028 / U+2029 are escaped because ensure_ascii=False
    emits them raw while JS reads them as line terminators. All three only ever
    occur inside JSON string values, so no replacement can break the structure.
    """
    return (json.dumps(obj, ensure_ascii=False)
            .replace("<", "\\u003c")
            .replace("\u2028", "\\u2028")
            .replace("\u2029", "\\u2029"))


def render_page(*, questions, domains_js, ui, per_domain, pass_score, pass_pct,
                exam_minutes=120, unscored=0, legacy_tasks=None,
                store_key, lang_attr, title, page_title, out_path,
                view="exam", bank_href=None, exam_href=None, groups_js=None,
                report_map=None, exam_code="CCAR-F"):
    """Render one quiz page plus the JSON bank it fetches at boot.

    Returns the emitted paths; scripts/build-pages.mjs and
    utils/build_cheatsheet.py read the bank from that file rather than from the
    generated markup.

    `per_domain` maps domain IDs to scored quotas. Only full attempts add
    `unscored` questions. Each track supplies its own practice thresholds.

    `view` is "exam" (the quiz, linking to `bank_href`) or "bank" (the browse
    view alone, linking back to `exam_href`). Hrefs are relative to the
    published docs/practical/ layout, where scripts/build-pages.mjs renames
    the files, so they do not resolve inside dist/. `groups_js` optionally
    maps an item `group` key to a heading, replacing domains as the bank's
    top-level grouping.
    """
    bank_by_domain = Counter(str(q["domain"]) for q in questions)
    full_draw = sum(per_domain.values()) + unscored
    if len({q["id"] for q in questions}) != len(questions):
        raise ValueError(f"{exam_code}: repeated question IDs")
    if full_draw > len(questions) or any(bank_by_domain[d] < n for d, n in per_domain.items()):
        raise ValueError(f"{exam_code}: insufficient questions for the requested draw")
    # The bank goes to its own file, named by content hash, so the practice page
    # and its bank twin name the same URL and download it once between them. The
    # escaping _payload() applies is for inline <script> only; a standalone .json
    # is fetched and parsed, never parsed as JavaScript.
    bank_json = json.dumps([_public(q) for q in questions], ensure_ascii=False)
    digest = hashlib.sha256(bank_json.encode("utf-8")).hexdigest()[:12]
    bank_name = f"{store_key}-{digest}.json"
    bank_path = os.path.join(os.path.dirname(out_path), "data", bank_name)
    os.makedirs(os.path.dirname(bank_path), exist_ok=True)
    with open(bank_path, "w", encoding="utf-8") as f:
        f.write(bank_json)
    # Drop this page's earlier hashes, or every edit to the bank would leave
    # another copy behind for the site build to publish.
    for stale in glob.glob(os.path.join(os.path.dirname(bank_path), f"{store_key}-*.json")):
        if os.path.basename(stale) != bank_name:
            os.remove(stale)

    # The data-driven payloads go in last: question and objective text can hold
    # anything, and an earlier injection would let it be rewritten by a later
    # replace.
    with open(os.path.join(ROOT_DIR, "scripts", "report-migration.js"), encoding="utf-8") as f:
        migration = f.read()
    js = (JS.replace("__PER_DOMAIN__", _payload(per_domain))
            .replace("__UNSCORED__", str(unscored))
            .replace("__REPORT_MIGRATION__", migration)
            .replace("__LEGACY_TASKS__", _payload(legacy_tasks))
            .replace("__PASS_SCORE__", str(pass_score))
            .replace("__STOREKEY__", store_key)
            .replace("__PASS__", str(pass_pct))
            .replace("__UI__", _payload(ui))
            .replace("__DOMAINS__", _payload(domains_js))
            .replace("__GROUPS__", _payload(groups_js))
            .replace("__REPORT_SUBDOMAINS__", _payload(report_map or {}))
            .replace("__EXAM_MINUTES__", str(exam_minutes))
            .replace("__EXAM_CODE__", exam_code)
            .replace("__BANK_ONLY__", "true" if view == "bank" else "false")
            .replace("__BANK_URL__", f"data/{bank_name}"))

    favicon_tag = (f'<link rel="icon" type="image/png" href="{_FAVICON_DATA_URI}">'
                   if _FAVICON_DATA_URI else "")
    lang = lang_attr

    # Every label the engine writes on boot is rendered here as well. They sit in
    # a wrapping header above the scrolling shell, so text arriving late rewraps
    # the row and shifts the whole page down — on a phone that was most of the
    # page's layout shift. The values below are what a fresh visitor always
    # gets: the full draw over all domains, in study mode, nothing missed yet.
    # Match drawCount in JavaScript, including its minimum of one per domain.
    quick_draw = sum(max(1, int(n / 3 + 0.5)) for n in per_domain.values() if n)
    draw_note = (ui["draw_note_full"].replace("{n}", str(full_draw))
                 .replace("{bank}", str(len(questions))))
    length_full_label = ui["length_full"].replace("{n}", str(full_draw))
    length_quick_label = ui["length_quick"].replace("{n}", str(quick_draw))

    # Phone sheets carry their own close button; desktop never shows it.
    sheet_close = (f'<button type="button" class="sheet-close" aria-label="{ui["close"]}" '
                   'onclick="closeSheet()">&#10005;</button>')
    ravn_topbar = (
        '<header class="ravn-topbar">'
        '<a class="ravn-brand" href="../index.html" aria-label="Ravn — Claude Certified Architect">'
        f'{RAVN_LOGO_SVG}<span class="ravn-brand-tagline">Claude Certified Architect</span></a>'
        '<div class="mode-controls sheet" id="optionsSheet" aria-labelledby="optionsTitle">'
        f'{sheet_close}'
        f'<h2 class="sheet-title" id="optionsTitle">{ui["options"]}</h2>'
        '<div class="mode-toggle">'
        f'<button type="button" id="modeStudy" aria-pressed="false" onclick="setMode(\'study\')">{ui["mode_study"]}</button>'
        f'<button type="button" id="modeExam" aria-pressed="false" onclick="setMode(\'exam\')">{ui["mode_exam"]}</button>'
        '</div>'
        f'<div class="mode-toggle length-toggle" role="group" aria-label="{ui["length_aria"]}">'
        f'<button type="button" id="lengthFull" aria-pressed="false" onclick="setLength(\'full\')">{length_full_label}</button>'
        f'<button type="button" id="lengthQuick" aria-pressed="false" onclick="setLength(\'quick\')">{length_quick_label}</button>'
        '</div>'
        f'<select class="focus-select" id="focusSelect" aria-label="{ui["focus_label"]}" onchange="setFocus(this.value)"><option value="all">{ui["focus_all"]}</option></select>'
        '<button type="button" class="nav-btn new-draw-btn" id="newDrawBtn" onclick="newDraw()">'
        f'<span class="dn-icon">&#10227;</span>{ui["new_set"]}</button>'
        f'<button type="button" class="nav-btn misses-btn" id="missesBtn" '
        f'aria-pressed="false" aria-label="{ui["misses_label"]}" '
        f'title="{ui["misses_label"]}" onclick="toggleMisses()" disabled>{ui["misses_empty"]}</button>'
        + (f'<a class="nav-btn browse-btn" href="{bank_href}">{ui["bank_link"]}</a>' if bank_href else "")
        + f'<span class="mode-hint" id="modeHint">{ui["mode_hint_study"]}</span>'
        f'<p class="sheet-note" id="drawNoteSheet">{draw_note}</p>'
        '</div>'
        '<button type="button" class="options-btn" aria-controls="optionsSheet" aria-expanded="false" '
        f'onclick="openSheet(\'optionsSheet\', this)">{SLIDERS_SVG}{ui["options"]}</button>'
        '</header>'
    )
    bank_topbar = (
        '<header class="ravn-topbar">'
        '<a class="ravn-brand" href="../index.html" aria-label="Ravn — Claude Certified Architect">'
        f'{RAVN_LOGO_SVG}<span class="ravn-brand-tagline">Claude Certified Architect</span></a>'
        '<div class="mode-controls">'
        + (f'<a class="nav-btn" href="{exam_href}">{ui["exam_link"]}</a>' if exam_href else "")
        + '</div></header>'
    )

    # Rendered inside the node the engine's first paint overwrites, so the
    # skeleton needs no teardown of its own.
    skeleton = (f'<div class="skeleton">'
                f'<p class="sk-status" role="status">{ui["loading"]}</p>'
                '<div class="sk-bar w60"></div>'
                '<div class="sk-bar tall"></div>'
                '<div class="sk-bar w80"></div>'
                '<div class="sk-opt"></div><div class="sk-opt"></div>'
                '<div class="sk-opt"></div><div class="sk-opt"></div>'
                '</div>')
    browse_screen = f"""<div class="screen" id="browseScreen">
        <div class="browse-head">
          <h1>{ui['browse_title']}</h1>
          <select class="focus-select" id="browseDomain" aria-label="{ui['browse_domain']}" onchange="setBrowseDomain(this.value)"></select>
          <input type="search" class="browse-search" id="browseSearch" placeholder="{ui['browse_search']}" aria-label="{ui['browse_search']}" oninput="onBrowseSearch(this.value)">
          <span class="browse-count" id="browseCount"></span>
        </div>
        <div class="browse-list" id="browseList">{skeleton}</div>
      </div>"""
    if view == "bank":
        body = f"""{bank_topbar}
<div class="shell bank">
  <nav class="sidebar sheet" id="tocSheet" aria-label="{ui['browse_title']}">
    {sheet_close}
    <div class="sidebar-header">{ui['topics']}</div>
    <div class="sidebar-scroll" id="bankToc"></div>
  </nav>
  <main class="main">
    <div class="content">
      {browse_screen}
    </div>
  </main>
</div>
<button type="button" class="toc-fab" aria-controls="tocSheet" aria-expanded="false" onclick="openSheet('tocSheet', this)">{ui['topics']}</button>
<div class="sheet-backdrop" id="sheetBackdrop" hidden onclick="closeSheet()"></div>"""
    else:
        body = f"""<a class="skip-link" href="#qCard">{ui['skip_to_question']}</a>
{ravn_topbar}
<div class="draw-note" id="drawNote"><span class="dn-icon">&#10227;</span>{draw_note}</div>
<div class="shell">
  <nav class="sidebar sheet" id="qNavSheet" aria-label="{ui['questions']}">
    {sheet_close}
    <h2 class="sidebar-header">{ui['questions']}</h2>
    <div class="sidebar-progress">{ui['answered']}: <span id="answeredCount">0</span> / <span id="totalCount">{full_draw}</span></div>
    <div class="sidebar-scroll" id="sidebarList"></div>
    <div class="sheet-foot"><button type="button" class="nav-btn" id="finishBtnSheet" onclick="closeSheet(); showSummary()">{ui['finish']}</button></div>
  </nav>
  <main class="main">
    <div class="topbar">
      <div class="q-progress" aria-hidden="true"><div id="qProgress"></div></div>
      <h1 class="topbar-title">{title}</h1>
      <div class="topbar-nav" id="qNav">
        <span class="q-counter" id="qCounter">1 / {full_draw}</span>
        <span class="exam-timer" id="examTimer" hidden></span>
        <button type="button" class="nav-btn" id="prevBtn" onclick="navigate(-1)" disabled>{ui['prev']}</button>
        <button type="button" class="nav-toggle" id="navToggle" aria-controls="qNavSheet" aria-expanded="false" onclick="openSheet('qNavSheet', this)"><span class="visually-hidden">{ui['jump_to']}: </span><span id="qCounterM">1 / {full_draw}</span><span class="nav-toggle-caret" aria-hidden="true">&#9650;</span></button>
        <button type="button" class="nav-btn primary" id="nextBtn" onclick="navigate(1)">{ui['next']}</button>
        <button type="button" class="nav-btn finish" id="finishBtn" onclick="showSummary()">{ui['finish']}</button>
      </div>
    </div>
    <div class="content">
      <div class="screen active" id="questionScreen"><div class="q-card" id="qCard">{skeleton}</div></div>
      <div class="screen" id="summaryScreen"><div class="summary show" id="summaryContent"></div></div>
    </div>
    <p class="visually-hidden" id="liveStatus" role="status" aria-live="polite"></p>
  </main>
</div>
<div class="sheet-backdrop" id="sheetBackdrop" hidden onclick="closeSheet()"></div>"""

    HTML = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="theme-color" content="#0E0E0E">
<title>{page_title}</title>
{favicon_tag}
<link rel="preload" as="font" type="font/woff2" crossorigin href="../assets/Inter-variable.woff2">
<link rel="preload" as="font" type="font/woff2" crossorigin href="../assets/JetBrainsMono-variable.woff2">
<link rel="stylesheet" href="../assets/fonts.css">
<style>{CSS}</style>
</head>
<body>
{body}
<script>{js}</script>
</body>
</html>"""

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(HTML)
    name = os.path.basename(out_path)
    # A manifest, so the downstream consumers (scripts/build-pages.mjs and
    # utils/build_cheatsheet.py) can find a page's bank without parsing the
    # generated markup for it.
    manifest_path = os.path.join(os.path.dirname(out_path), "banks.json")
    manifest = {}
    if os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
    manifest[name] = f"data/{bank_name}"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"Written: {name}  ({len(HTML):,} bytes shell + {len(bank_json):,} bytes "
          f"bank, {len(questions)} questions) -> data/{bank_name}")
    return {"html": out_path, "bank": bank_path, "bank_url": f"data/{bank_name}"}


def build(lang):
    """Architect Foundations draws 60 questions by official domain weight."""
    questions = exam_data.load(lang)
    exam = exam_data.BLUEPRINT["_exam"]
    domains_js = {
        str(d): {"name": exam_data.DOMAIN_NAMES[lang][d], "weight": w}
        for d, (_, w) in exam_data.DOMAINS.items()
    }
    common = dict(
        domains_js=domains_js,
        ui=UI[lang],
        per_domain=expected_draw(domains_js, exam["scored_items"]),
        unscored=exam["unscored_items"],
        exam_minutes=exam["minutes"],
        exam_code=exam["code"],
        pass_score=exam["pass_score"],
        pass_pct=round(exam["pass_score"] / exam["scale"][1] * 100),
        store_key=f"ccaf-exam-{lang}",
        lang_attr=lang,
        report_map=json.load(open(os.path.join(DATA_DIR, "objectives.json"), encoding="utf-8")).get("objective_subdomains", {}),
    )
    render_page(
        questions=questions,
        title=LANG_TITLES[lang],
        page_title=f"{LANG_TITLES[lang]} · {LANG_LABELS[lang]} · Ravn",
        out_path=os.path.join(ROOT_DIR, "ccaf", "dist", f"exam_{lang}.html"),
        bank_href=f"bank-{lang}.html",
        **common,
    )
    # The bank groups Foundations by score-report theme (objectives.json),
    # attached as `group` by exam_data, because those objectives cut across domains.
    themes = exam_data.objective_themes()
    render_page(
        questions=questions,
        title=UI[lang]["browse_title"],
        page_title=f"Architect Foundations · {UI[lang]['browse_title']} · {LANG_LABELS[lang]} · Ravn",
        out_path=os.path.join(ROOT_DIR, "ccaf", "dist", f"bank_{lang}.html"),
        view="bank",
        exam_href=f"{lang}.html",
        groups_js=themes,
        **common,
    )


def main():
    langs = sys.argv[1:] if len(sys.argv) > 1 else list(LANG_TITLES.keys())
    for lang in langs:
        build(lang)


if __name__ == "__main__":
    main()
