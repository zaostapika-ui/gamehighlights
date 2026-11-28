import json
import math
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
from array import array
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

APP_DIR = os.path.dirname(os.path.abspath(__file__))
JOBS_DIR = os.path.join(APP_DIR, "jobs")
OUT_DIR = os.path.join(APP_DIR, "output")
SETTINGS_FILE = os.path.join(APP_DIR, "settings.json")
CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0

LANGUAGES = [
    ("ru", "Русский"),
    ("en", "English"),
    ("es", "Español"),
    ("pt", "Português"),
    ("fr", "Français"),
]
LANG_CODES = [c for c, _ in LANGUAGES]
PRESET_KEYS = ["none", "169", "916", "11", "manual"]
LANG = "ru"

TRANSLATIONS = {
    "ru": {
        "app_title": "GameHighlights — отбор лучших моментов",
        "app_tag": "GameHighlights",
        "subtitle": "отбор лучших моментов из записи",
        "card_video": "ВИДЕО", "card_search": "ЧТО ИСКАТЬ", "card_crop": "ОБРЕЗКА КАДРА",
        "card_extra": "ВСТУПЛЕНИЕ И МУЗЫКА", "card_moments": "МОМЕНТЫ", "card_hint": "ПОДСКАЗКА",
        "btn_choose_video": "Выбрать видео…", "btn_open_out": "Папка результата",
        "no_video": "Видео не выбрано",
        "dur_min": "Длительность, мин", "clip_from": "Фрагмент от, с", "clip_to": "Фрагмент до, с",
        "cb_audio": "Громкие моменты", "cb_scene": "Активные сцены", "cb_fast": "Быстрый режим",
        "preset_none": "Без обрезки", "preset_169": "16:9 — убрать чёрные поля",
        "preset_916": "9:16 — вертикаль", "preset_11": "1:1 — квадрат", "preset_manual": "Вручную",
        "btn_preview": "Предпросмотр", "btn_reset": "Сброс",
        "crop_left": "Слева", "crop_top": "Сверху", "crop_right": "Справа", "crop_bottom": "Снизу",
        "no_frame": "нет кадра", "lbl_intro": "Вступление", "lbl_music": "Музыка", "lbl_volume": "Громкость",
        "moments_hint": "клик по ✓ · двойной — границы",
        "col_n": "№", "col_start": "Начало", "col_end": "Конец", "col_dur": "Длина", "col_score": "Оценка",
        "no_moments": "Моменты не найдены",
        "btn_analyze": "Анализировать", "btn_render": "Рендерить ролик", "btn_stop": "Остановить",
        "status_ready": "Готов к работе", "status_reading": "Читаю параметры файла…",
        "status_file_ready": "Файл готов. Жми «Анализировать».",
        "status_read_fail": "Не удалось прочитать файл",
        "status_analyzing_audio": "Слушаю звук: ищу громкие места…",
        "status_analyzing_scene": "Смотрю видео: ищу резкие смены кадра…",
        "status_selecting": "Отбираю лучшие фрагменты…",
        "status_done_analyze": "Готово: моменты подобраны. Проверь список и жми «Рендерить».",
        "status_stopping": "Останавливаю…", "status_stopped": "Остановлено",
        "status_render_stopped": "Рендер остановлен", "status_prep_intro": "Готовлю вступление…",
        "status_cut_seg": "Режу фрагмент {i} из {n} ({a}–{b})…", "status_concat": "Склеиваю фрагменты…",
        "status_music": "Добавляю музыку…", "status_saving": "Сохраняю…",
        "status_nvenc_fallback": "NVENC не сработал, переключаюсь на процессор…",
        "status_intro_reencode": "Вступление требует перекодирования — обрабатываю…",
        "status_cut_fast": "Вырезаю фрагмент {i} из {n}…", "status_concat_short": "Склеиваю…",
        "err_title": "Ошибка", "err_no_ffmpeg_short": "Нет ffmpeg",
        "err_no_ffmpeg_long": "Не найден ffmpeg.\n\nПоложи файлы ffmpeg.exe и ffprobe.exe в папку:\n",
        "status_no_ffmpeg": "ffmpeg не найден — положи его в папку ffmpeg рядом с app.py",
        "msg_no_ffmpeg_put": "Положи ffmpeg.exe в папку ffmpeg рядом с приложением.",
        "warn_need_video": "Нет видео", "msg_choose_video_first": "Сначала выбери видео.",
        "warn_preset": "Выбери видео — пресеты считаются от его размера.",
        "err_numbers": "Проверь числовые поля.",
        "err_clip_order": "«Фрагмент от» должно быть меньше «до».",
        "err_no_moments": "Нет моментов", "msg_no_moments": "Сначала проанализируй видео и выбери моменты.",
        "err_nothing_found": "Не удалось найти подходящие моменты. Попробуй уменьшить длину фрагмента.",
        "q_fast_title": "Быстрый режим",
        "q_fast_text": "Обрезка кадра требует перекодирования.\nОтключить быстрый режим для этого рендера?",
        "dlg_bounds": "Границы фрагмента", "lbl_start_sec": "Начало, сек:", "lbl_end_sec": "Конец, сек:",
        "btn_save": "Сохранить", "err_numbers_short": "Введи числа в секундах",
        "err_end_gt_start": "Конец должен быть больше начала",
        "fd_choose_video": "Выбери видео", "fd_files_all": "Все файлы", "fd_video": "Видео",
        "fd_intro": "Файл вступления", "fd_music": "Музыка", "fd_audio": "Аудио",
        "fd_save": "Куда сохранить ролик",
        "sum_source_dur": "Длительность исходника: ",
        "sum_selected": "Выбрано: {a} из {b} ({n} из {m} фрагментов)",
        "meta_no_audio": ", без звука", "chip_nvenc_check": "NVENC проверяю",
        "err_no_videotrack": "В файле нет видеодорожки",
        "err_concat": "Не удалось склеить:\n", "err_intro": "Не удалось обработать вступление",
        "err_intro2": "Не удалось обработать вступление:\n",
        "err_music": "Не удалось наложить музыку:\n",
        "err_cut": "Ошибка при нарезке фрагмента:\n", "err_cut_fast": "Ошибка нарезки:\n",
        "done_prefix": "Готово: ", "unit_s": "с",
        "hint": "Клик по ✓ — включить или убрать фрагмент, двойной клик — поправить его границы.\n"
                "Музыка зацикливается и гаснет в конце. 9:16 и 1:1 — для Shorts, Reels и Клипов.",
        "lang_busy": "Дождись окончания текущей операции, чтобы сменить язык.",
    },
    "en": {
        "app_title": "GameHighlights — best moments picker",
        "app_tag": "GameHighlights",
        "subtitle": "best moments from your recording",
        "card_video": "VIDEO", "card_search": "WHAT TO LOOK FOR", "card_crop": "FRAME CROP",
        "card_extra": "INTRO AND MUSIC", "card_moments": "MOMENTS", "card_hint": "TIP",
        "btn_choose_video": "Choose video…", "btn_open_out": "Output folder",
        "no_video": "No video selected",
        "dur_min": "Length, min", "clip_from": "Clip from, s", "clip_to": "Clip to, s",
        "cb_audio": "Loud moments", "cb_scene": "Active scenes", "cb_fast": "Fast mode",
        "preset_none": "No crop", "preset_169": "16:9 — remove black bars",
        "preset_916": "9:16 — vertical", "preset_11": "1:1 — square", "preset_manual": "Manual",
        "btn_preview": "Preview", "btn_reset": "Reset",
        "crop_left": "Left", "crop_top": "Top", "crop_right": "Right", "crop_bottom": "Bottom",
        "no_frame": "no frame", "lbl_intro": "Intro", "lbl_music": "Music", "lbl_volume": "Volume",
        "moments_hint": "click ✓ · double-click to edit",
        "col_n": "No", "col_start": "Start", "col_end": "End", "col_dur": "Length", "col_score": "Score",
        "no_moments": "No moments yet",
        "btn_analyze": "Analyze", "btn_render": "Render video", "btn_stop": "Stop",
        "status_ready": "Ready", "status_reading": "Reading file info…",
        "status_file_ready": "File ready. Press «Analyze».",
        "status_read_fail": "Could not read the file",
        "status_analyzing_audio": "Listening: finding loud moments…",
        "status_analyzing_scene": "Scanning: finding scene cuts…",
        "status_selecting": "Picking the best clips…",
        "status_done_analyze": "Done: moments found. Check the list and press «Render».",
        "status_stopping": "Stopping…", "status_stopped": "Stopped",
        "status_render_stopped": "Render stopped", "status_prep_intro": "Preparing intro…",
        "status_cut_seg": "Cutting clip {i} of {n} ({a}–{b})…", "status_concat": "Joining clips…",
        "status_music": "Adding music…", "status_saving": "Saving…",
        "status_nvenc_fallback": "NVENC failed, switching to CPU…",
        "status_intro_reencode": "Intro needs re-encoding — processing…",
        "status_cut_fast": "Cutting clip {i} of {n}…", "status_concat_short": "Joining…",
        "err_title": "Error", "err_no_ffmpeg_short": "No ffmpeg",
        "err_no_ffmpeg_long": "ffmpeg not found.\n\nPut ffmpeg.exe and ffprobe.exe into:\n",
        "status_no_ffmpeg": "ffmpeg not found — put it into the ffmpeg folder next to app.py",
        "msg_no_ffmpeg_put": "Put ffmpeg.exe into the ffmpeg folder next to the app.",
        "warn_need_video": "No video", "msg_choose_video_first": "Choose a video first.",
        "warn_preset": "Choose a video first — presets depend on its size.",
        "err_numbers": "Check the number fields.",
        "err_clip_order": "«Clip from» must be less than «Clip to».",
        "err_no_moments": "No moments", "msg_no_moments": "Analyze the video and select moments first.",
        "err_nothing_found": "No suitable moments found. Try shorter clips.",
        "q_fast_title": "Fast mode",
        "q_fast_text": "Cropping requires re-encoding.\nTurn fast mode off for this render?",
        "dlg_bounds": "Clip boundaries", "lbl_start_sec": "Start, sec:", "lbl_end_sec": "End, sec:",
        "btn_save": "Save", "err_numbers_short": "Enter numbers in seconds",
        "err_end_gt_start": "End must be greater than start",
        "fd_choose_video": "Choose video", "fd_files_all": "All files", "fd_video": "Video",
        "fd_intro": "Intro file", "fd_music": "Music", "fd_audio": "Audio",
        "fd_save": "Save video as",
        "sum_source_dur": "Source duration: ",
        "sum_selected": "Selected: {a} of {b} ({n} of {m} clips)",
        "meta_no_audio": ", no audio", "chip_nvenc_check": "NVENC checking",
        "err_no_videotrack": "No video stream in file",
        "err_concat": "Could not join:\n", "err_intro": "Could not process intro",
        "err_intro2": "Could not process intro:\n",
        "err_music": "Could not add music:\n",
        "err_cut": "Error cutting clip:\n", "err_cut_fast": "Cutting error:\n",
        "done_prefix": "Done: ", "unit_s": "s",
        "hint": "Click ✓ to include or drop a clip, double-click to edit its bounds.\n"
                "Music loops and fades out at the end. 9:16 and 1:1 — for Shorts, Reels and Clips.",
        "lang_busy": "Wait for the current operation to finish before switching language.",
    },
    "es": {
        "app_title": "GameHighlights — mejores momentos",
        "app_tag": "GameHighlights",
        "subtitle": "los mejores momentos de tu grabación",
        "card_video": "VÍDEO", "card_search": "QUÉ BUSCAR", "card_crop": "RECORTE DE IMAGEN",
        "card_extra": "INTRO Y MÚSICA", "card_moments": "MOMENTOS", "card_hint": "CONSEJO",
        "btn_choose_video": "Elegir vídeo…", "btn_open_out": "Carpeta de salida",
        "no_video": "Vídeo no elegido",
        "dur_min": "Duración, min", "clip_from": "Clip desde, s", "clip_to": "Clip hasta, s",
        "cb_audio": "Momentos ruidosos", "cb_scene": "Escenas activas", "cb_fast": "Modo rápido",
        "preset_none": "Sin recorte", "preset_169": "16:9 — quitar barras negras",
        "preset_916": "9:16 — vertical", "preset_11": "1:1 — cuadrado", "preset_manual": "Manual",
        "btn_preview": "Vista previa", "btn_reset": "Restablecer",
        "crop_left": "Izq.", "crop_top": "Arriba", "crop_right": "Der.", "crop_bottom": "Abajo",
        "no_frame": "sin imagen", "lbl_intro": "Intro", "lbl_music": "Música", "lbl_volume": "Volumen",
        "moments_hint": "clic en ✓ · doble clic — bordes",
        "col_n": "Nº", "col_start": "Inicio", "col_end": "Fin", "col_dur": "Duración", "col_score": "Nota",
        "no_moments": "Aún no hay momentos",
        "btn_analyze": "Analizar", "btn_render": "Renderizar vídeo", "btn_stop": "Detener",
        "status_ready": "Listo", "status_reading": "Leyendo datos del archivo…",
        "status_file_ready": "Archivo listo. Pulsa «Analizar».",
        "status_read_fail": "No se pudo leer el archivo",
        "status_analyzing_audio": "Escuchando: busco momentos fuertes…",
        "status_analyzing_scene": "Revisando: busco cambios de escena…",
        "status_selecting": "Seleccionando los mejores clips…",
        "status_done_analyze": "Listo: momentos encontrados. Revisa la lista y pulsa «Renderizar».",
        "status_stopping": "Deteniendo…", "status_stopped": "Detenido",
        "status_render_stopped": "Render detenido", "status_prep_intro": "Preparando la intro…",
        "status_cut_seg": "Cortando clip {i} de {n} ({a}–{b})…", "status_concat": "Uniendo clips…",
        "status_music": "Añadiendo música…", "status_saving": "Guardando…",
        "status_nvenc_fallback": "NVENC falló, cambio al procesador…",
        "status_intro_reencode": "La intro necesita recodificación — procesando…",
        "status_cut_fast": "Cortando clip {i} de {n}…", "status_concat_short": "Uniendo…",
        "err_title": "Error", "err_no_ffmpeg_short": "Sin ffmpeg",
        "err_no_ffmpeg_long": "No se encuentra ffmpeg.\n\nColoca ffmpeg.exe y ffprobe.exe en:\n",
        "status_no_ffmpeg": "ffmpeg no encontrado — colócalo en la carpeta ffmpeg junto a app.py",
        "msg_no_ffmpeg_put": "Coloca ffmpeg.exe en la carpeta ffmpeg junto a la aplicación.",
        "warn_need_video": "Sin vídeo", "msg_choose_video_first": "Primero elige un vídeo.",
        "warn_preset": "Elige un vídeo: los ajustes dependen de su tamaño.",
        "err_numbers": "Revisa los campos numéricos.",
        "err_clip_order": "«Clip desde» debe ser menor que «hasta».",
        "err_no_moments": "Sin momentos", "msg_no_moments": "Primero analiza el vídeo y elige momentos.",
        "err_nothing_found": "No se encontraron momentos adecuados. Prueba clips más cortos.",
        "q_fast_title": "Modo rápido",
        "q_fast_text": "El recorte requiere recodificar.\n¿Desactivar el modo rápido para este render?",
        "dlg_bounds": "Bordes del clip", "lbl_start_sec": "Inicio, s:", "lbl_end_sec": "Fin, s:",
        "btn_save": "Guardar", "err_numbers_short": "Introduce números en segundos",
        "err_end_gt_start": "El fin debe ser mayor que el inicio",
        "fd_choose_video": "Elige un vídeo", "fd_files_all": "Todos los archivos", "fd_video": "Vídeo",
        "fd_intro": "Archivo de intro", "fd_music": "Música", "fd_audio": "Audio",
        "fd_save": "Guardar vídeo como",
        "sum_source_dur": "Duración del original: ",
        "sum_selected": "Elegido: {a} de {b} ({n} de {m} clips)",
        "meta_no_audio": ", sin audio", "chip_nvenc_check": "NVENC comprobando",
        "err_no_videotrack": "El archivo no tiene pista de vídeo",
        "err_concat": "No se pudo unir:\n", "err_intro": "No se pudo procesar la intro",
        "err_intro2": "No se pudo procesar la intro:\n",
        "err_music": "No se pudo añadir la música:\n",
        "err_cut": "Error al cortar el clip:\n", "err_cut_fast": "Error de corte:\n",
        "done_prefix": "Listo: ", "unit_s": "s",
        "hint": "Clic en ✓ para incluir o quitar un clip; doble clic para editar sus bordes.\n"
                "La música se repite y se desvanece al final. 9:16 y 1:1 — para Shorts, Reels y Clips.",
        "lang_busy": "Espera a que termine la operación actual para cambiar el idioma.",
    },
    "pt": {
        "app_title": "GameHighlights — melhores momentos",
        "app_tag": "GameHighlights",
        "subtitle": "os melhores momentos da sua gravação",
        "card_video": "VÍDEO", "card_search": "O QUE PROCURAR", "card_crop": "CORTE DE IMAGEM",
        "card_extra": "INTRO E MÚSICA", "card_moments": "MOMENTOS", "card_hint": "DICA",
        "btn_choose_video": "Escolher vídeo…", "btn_open_out": "Pasta de saída",
        "no_video": "Nenhum vídeo escolhido",
        "dur_min": "Duração, min", "clip_from": "Clipe de, s", "clip_to": "Clipe até, s",
        "cb_audio": "Momentos altos", "cb_scene": "Cenas ativas", "cb_fast": "Modo rápido",
        "preset_none": "Sem corte", "preset_169": "16:9 — remover tarjas",
        "preset_916": "9:16 — vertical", "preset_11": "1:1 — quadrado", "preset_manual": "Manual",
        "btn_preview": "Prévia", "btn_reset": "Limpar",
        "crop_left": "Esq.", "crop_top": "Cima", "crop_right": "Dir.", "crop_bottom": "Baixo",
        "no_frame": "sem imagem", "lbl_intro": "Intro", "lbl_music": "Música", "lbl_volume": "Volume",
        "moments_hint": "clique em ✓ · duplo clique — limites",
        "col_n": "Nº", "col_start": "Início", "col_end": "Fim", "col_dur": "Duração", "col_score": "Nota",
        "no_moments": "Nenhum momento ainda",
        "btn_analyze": "Analisar", "btn_render": "Renderizar vídeo", "btn_stop": "Parar",
        "status_ready": "Pronto", "status_reading": "Lendo informações do arquivo…",
        "status_file_ready": "Arquivo pronto. Clique em «Analisar».",
        "status_read_fail": "Não foi possível ler o arquivo",
        "status_analyzing_audio": "Ouvindo: procurando momentos altos…",
        "status_analyzing_scene": "Analisando: procurando cortes de cena…",
        "status_selecting": "Selecionando os melhores clipes…",
        "status_done_analyze": "Pronto: momentos encontrados. Confira a lista e clique em «Renderizar».",
        "status_stopping": "Parando…", "status_stopped": "Parado",
        "status_render_stopped": "Renderização parada", "status_prep_intro": "Preparando a intro…",
        "status_cut_seg": "Cortando clipe {i} de {n} ({a}–{b})…", "status_concat": "Juntando clipes…",
        "status_music": "Adicionando música…", "status_saving": "Salvando…",
        "status_nvenc_fallback": "NVENC falhou, usando o processador…",
        "status_intro_reencode": "A intro precisa ser recodificada — processando…",
        "status_cut_fast": "Cortando clipe {i} de {n}…", "status_concat_short": "Juntando…",
        "err_title": "Erro", "err_no_ffmpeg_short": "Sem ffmpeg",
        "err_no_ffmpeg_long": "ffmpeg não encontrado.\n\nColoque ffmpeg.exe e ffprobe.exe em:\n",
        "status_no_ffmpeg": "ffmpeg não encontrado — coloque na pasta ffmpeg ao lado do app.py",
        "msg_no_ffmpeg_put": "Coloque ffmpeg.exe na pasta ffmpeg ao lado do aplicativo.",
        "warn_need_video": "Sem vídeo", "msg_choose_video_first": "Primeiro escolha um vídeo.",
        "warn_preset": "Escolha um vídeo: os ajustes dependem do tamanho.",
        "err_numbers": "Confira os campos numéricos.",
        "err_clip_order": "«Clipe de» deve ser menor que «até».",
        "err_no_moments": "Sem momentos", "msg_no_moments": "Primeiro analise o vídeo e escolha momentos.",
        "err_nothing_found": "Nenhum momento adequado. Tente clipes mais curtos.",
        "q_fast_title": "Modo rápido",
        "q_fast_text": "O corte exige recodificação.\nDesativar o modo rápido para esta renderização?",
        "dlg_bounds": "Limites do clipe", "lbl_start_sec": "Início, s:", "lbl_end_sec": "Fim, s:",
        "btn_save": "Salvar", "err_numbers_short": "Digite números em segundos",
        "err_end_gt_start": "O fim deve ser maior que o início",
        "fd_choose_video": "Escolha um vídeo", "fd_files_all": "Todos os arquivos", "fd_video": "Vídeo",
        "fd_intro": "Arquivo de intro", "fd_music": "Música", "fd_audio": "Áudio",
        "fd_save": "Salvar vídeo como",
        "sum_source_dur": "Duração do original: ",
        "sum_selected": "Escolhido: {a} de {b} ({n} de {m} clipes)",
        "meta_no_audio": ", sem áudio", "chip_nvenc_check": "NVENC verificando",
        "err_no_videotrack": "O arquivo não tem faixa de vídeo",
        "err_concat": "Não foi possível juntar:\n", "err_intro": "Não foi possível processar a intro",
        "err_intro2": "Não foi possível processar a intro:\n",
        "err_music": "Não foi possível adicionar a música:\n",
        "err_cut": "Erro ao cortar o clipe:\n", "err_cut_fast": "Erro no corte:\n",
        "done_prefix": "Pronto: ", "unit_s": "s",
        "hint": "Clique em ✓ para incluir ou tirar um clipe; duplo clique para editar os limites.\n"
                "A música repete e some no final. 9:16 e 1:1 — para Shorts, Reels e Clipes.",
        "lang_busy": "Aguarde o fim da operação atual para trocar o idioma.",
    },
    "fr": {
        "app_title": "GameHighlights — meilleurs moments",
        "app_tag": "GameHighlights",
        "subtitle": "les meilleurs moments de votre enregistrement",
        "card_video": "VIDÉO", "card_search": "QUOI CHERCHER", "card_crop": "RECADRAGE",
        "card_extra": "INTRO ET MUSIQUE", "card_moments": "MOMENTS", "card_hint": "ASTUCE",
        "btn_choose_video": "Choisir une vidéo…", "btn_open_out": "Dossier de sortie",
        "no_video": "Aucune vidéo choisie",
        "dur_min": "Durée, min", "clip_from": "Extrait de, s", "clip_to": "Extrait à, s",
        "cb_audio": "Moments forts", "cb_scene": "Scènes actives", "cb_fast": "Mode rapide",
        "preset_none": "Sans recadrage", "preset_169": "16:9 — enlever les bandes",
        "preset_916": "9:16 — vertical", "preset_11": "1:1 — carré", "preset_manual": "Manuel",
        "btn_preview": "Aperçu", "btn_reset": "Réinitialiser",
        "crop_left": "Gauche", "crop_top": "Haut", "crop_right": "Droite", "crop_bottom": "Bas",
        "no_frame": "pas d'image", "lbl_intro": "Intro", "lbl_music": "Musique", "lbl_volume": "Volume",
        "moments_hint": "clic sur ✓ · double-clic — limites",
        "col_n": "N°", "col_start": "Début", "col_end": "Fin", "col_dur": "Durée", "col_score": "Note",
        "no_moments": "Aucun moment pour l'instant",
        "btn_analyze": "Analyser", "btn_render": "Générer la vidéo", "btn_stop": "Arrêter",
        "status_ready": "Prêt", "status_reading": "Lecture des infos du fichier…",
        "status_file_ready": "Fichier prêt. Cliquez sur « Analyser ».",
        "status_read_fail": "Impossible de lire le fichier",
        "status_analyzing_audio": "Écoute : recherche des moments forts…",
        "status_analyzing_scene": "Analyse : recherche des changements de plan…",
        "status_selecting": "Sélection des meilleurs extraits…",
        "status_done_analyze": "Terminé : moments trouvés. Vérifiez la liste puis cliquez sur « Générer ».",
        "status_stopping": "Arrêt…", "status_stopped": "Arrêté",
        "status_render_stopped": "Génération arrêtée", "status_prep_intro": "Préparation de l'intro…",
        "status_cut_seg": "Découpe de l'extrait {i} sur {n} ({a}–{b})…", "status_concat": "Assemblage des extraits…",
        "status_music": "Ajout de la musique…", "status_saving": "Enregistrement…",
        "status_nvenc_fallback": "NVENC a échoué, passage au processeur…",
        "status_intro_reencode": "L'intro doit être réencodée — traitement…",
        "status_cut_fast": "Découpe de l'extrait {i} sur {n}…", "status_concat_short": "Assemblage…",
        "err_title": "Erreur", "err_no_ffmpeg_short": "Pas de ffmpeg",
        "err_no_ffmpeg_long": "ffmpeg introuvable.\n\nPlacez ffmpeg.exe et ffprobe.exe dans :\n",
        "status_no_ffmpeg": "ffmpeg introuvable — placez-le dans le dossier ffmpeg à côté de app.py",
        "msg_no_ffmpeg_put": "Placez ffmpeg.exe dans le dossier ffmpeg à côté de l'application.",
        "warn_need_video": "Pas de vidéo", "msg_choose_video_first": "Choisissez d'abord une vidéo.",
        "warn_preset": "Choisissez une vidéo : les préréglages dépendent de sa taille.",
        "err_numbers": "Vérifiez les champs numériques.",
        "err_clip_order": "« Extrait de » doit être inférieur à « à ».",
        "err_no_moments": "Aucun moment", "msg_no_moments": "Analysez d'abord la vidéo et choisissez des moments.",
        "err_nothing_found": "Aucun moment adapté. Essayez des extraits plus courts.",
        "q_fast_title": "Mode rapide",
        "q_fast_text": "Le recadrage nécessite un réencodage.\nDésactiver le mode rapide pour cette génération ?",
        "dlg_bounds": "Limites de l'extrait", "lbl_start_sec": "Début, s :", "lbl_end_sec": "Fin, s :",
        "btn_save": "Enregistrer", "err_numbers_short": "Saisissez des nombres en secondes",
        "err_end_gt_start": "La fin doit être après le début",
        "fd_choose_video": "Choisir une vidéo", "fd_files_all": "Tous les fichiers", "fd_video": "Vidéo",
        "fd_intro": "Fichier d'intro", "fd_music": "Musique", "fd_audio": "Audio",
        "fd_save": "Enregistrer la vidéo sous",
        "sum_source_dur": "Durée de la source : ",
        "sum_selected": "Choisi : {a} sur {b} ({n} sur {m} extraits)",
        "meta_no_audio": ", sans audio", "chip_nvenc_check": "NVENC vérification",
        "err_no_videotrack": "Le fichier n'a pas de piste vidéo",
        "err_concat": "Impossible d'assembler :\n", "err_intro": "Impossible de traiter l'intro",
        "err_intro2": "Impossible de traiter l'intro :\n",
        "err_music": "Impossible d'ajouter la musique :\n",
        "err_cut": "Erreur de découpe :\n", "err_cut_fast": "Erreur de découpe :\n",
        "done_prefix": "Terminé : ", "unit_s": "s",
        "hint": "Clic sur ✓ pour inclure ou retirer un extrait ; double-clic pour modifier ses limites.\n"
                "La musique boucle et s'estompe à la fin. 9:16 et 1:1 — pour Shorts, Reels et Clips.",
        "lang_busy": "Attendez la fin de l'opération en cours pour changer de langue.",
    },
}


def tr(key, **kw):
    block = TRANSLATIONS.get(LANG) or TRANSLATIONS["ru"]
    s = block.get(key)
    if s is None:
        s = TRANSLATIONS["ru"].get(key, key)
    if kw:
        try:
            s = s.format(**kw)
        except (KeyError, IndexError, ValueError):
            pass
    return s


def lang_name(code):
    for c, name in LANGUAGES:
        if c == code:
            return name
    return LANGUAGES[0][1]


BG = "#12141a"
BG2 = "#171a21"
CARD = "#1c2028"
CARD2 = "#242a35"
STROKE = "#2c3340"
TEXT = "#e7eaf0"
MUTED = "#98a1b3"
ACCENT = "#7c5cff"
ACCENT2 = "#9d86ff"
OK_BG = "#1b3a2e"
OK_FG = "#4ade80"
ERR_BG = "#3a1f24"
ERR_FG = "#ff8a8a"



class Cancelled(Exception):
    pass


def find_exe(name):
    candidates = [
        os.path.join(APP_DIR, "ffmpeg", "bin", name + ".exe"),
        os.path.join(APP_DIR, "ffmpeg", name + ".exe"),
        os.path.join(APP_DIR, "bin", name + ".exe"),
    ]
    for p in candidates:
        if os.path.isfile(p):
            return p
    found = shutil.which(name)
    return found


FFMPEG = find_exe("ffmpeg")
FFPROBE = find_exe("ffprobe")


def run(cmd, timeout=None):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          creationflags=CREATE_NO_WINDOW, timeout=timeout)


def parse_rate(value):
    if not value or value == "0/0":
        return 30.0
    if "/" in value:
        a, b = value.split("/")[:2]
        try:
            a, b = float(a), float(b)
            if b:
                return a / b
        except ValueError:
            return 30.0
    try:
        return float(value)
    except ValueError:
        return 30.0


def probe(path):
    res = run([FFPROBE, "-v", "error", "-print_format", "json",
               "-show_format", "-show_streams", path])
    if res.returncode != 0:
        raise RuntimeError("ffprobe: " + res.stderr.decode("utf-8", "replace")[:400])
    data = json.loads(res.stdout.decode("utf-8", "replace"))
    v = None
    a = None
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and v is None:
            v = s
        if s.get("codec_type") == "audio" and a is None:
            a = s
    if v is None:
        raise RuntimeError("В файле нет видеодорожки")
    fps = parse_rate(v.get("avg_frame_rate")) or parse_rate(v.get("r_frame_rate"))
    duration = None
    try:
        duration = float(data.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        duration = None
    if not duration:
        try:
            duration = float(v.get("duration"))
        except (TypeError, ValueError):
            duration = 0.0
    return {
        "path": path,
        "duration": duration,
        "width": int(v.get("width") or 0),
        "height": int(v.get("height") or 0),
        "fps": fps,
        "has_audio": a is not None,
        "vcodec": v.get("codec_name"),
    }


def fmt_tc(t, short=False):
    t = max(0.0, float(t))
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    if h and not short:
        return f"{h}:{m:02d}:{s:04.1f}"
    total_m = int(t // 60)
    return f"{total_m:02d}:{s:04.1f}"


def normalize_db(values):
    if not values:
        return []
    ordered = sorted(values)
    n = len(ordered)
    p10 = ordered[min(n - 1, int(n * 0.10))]
    p92 = ordered[min(n - 1, int(n * 0.92))]
    span = max(p92 - p10, 1.0)
    out = []
    for v in values:
        x = (v - p10) / span
        out.append(0.0 if x < 0 else (1.0 if x > 1 else x))
    return out


def normalize_val(values):
    if not values:
        return []
    ordered = sorted(values)
    n = len(ordered)
    p50 = ordered[min(n - 1, int(n * 0.50))]
    p98 = ordered[min(n - 1, int(n * 0.98))]
    span = max(p98 - p50, 1e-6)
    return [max(0.0, min(1.0, (v - p50) / span)) for v in values]


def smooth(values, radius):
    if radius <= 0 or not values:
        return list(values)
    out = []
    n = len(values)
    for i in range(n):
        lo = max(0, i - radius)
        hi = min(n, i + radius + 1)
        chunk = values[lo:hi]
        out.append(sum(chunk) / len(chunk))
    return out


def extract_audio_levels(path, duration, cancel, progress, step=0.5, rate=8000):
    chunk = int(rate * step)
    cmd = [FFMPEG, "-v", "error", "-nostdin", "-i", path, "-vn",
           "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            creationflags=CREATE_NO_WINDOW)
    levels = []
    read = 0
    try:
        while True:
            if cancel():
                proc.kill()
                raise Cancelled()
            buf = proc.stdout.read(chunk * 2)
            if not buf:
                break
            if len(buf) < 2:
                break
            samples = array("h")
            samples.frombytes(buf[:len(buf) // 2 * 2])
            acc = 0
            for v in samples:
                acc += v * v
            rms = math.sqrt(acc / max(len(samples), 1))
            levels.append(20 * math.log10(rms / 32768.0 + 1e-9))
            read += 1
            if read % 40 == 0 and duration:
                progress(min(1.0, read * step / duration))
    finally:
        try:
            proc.stdout.close()
        except Exception:
            pass
        proc.wait()
    return levels


def extract_scene_events(path, duration, cancel, progress):
    cmd = [FFMPEG, "-hide_banner", "-nostdin", "-i", path, "-an",
           "-vf", "scale=320:-2,select='gt(scene,0.15)',metadata=print",
           "-f", "null", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            creationflags=CREATE_NO_WINDOW)
    events = []
    cur = [0.0]
    lines = [0]

    def pump():
        for raw in proc.stderr:
            line = raw.decode("utf-8", "replace")
            m = re.search(r"time=(\d+):(\d+):(\d+\.\d+)", line)
            if m and duration:
                t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
                cur[0] = t
                progress(min(1.0, t / duration))
                continue
            s = line.strip()
            fm = re.search(r"frame:\s*(\d+).*?pts_time:\s*([\d.]+)", s)
            if fm:
                cur[0] = float(fm.group(2))
                continue
            if "lavfi.scene_score=" in s:
                try:
                    score = float(s.split("lavfi.scene_score=")[1].split()[0])
                    events.append((cur[0], score))
                except (IndexError, ValueError):
                    pass
            lines[0] += 1

    th = threading.Thread(target=pump, daemon=True)
    th.start()
    try:
        while proc.poll() is None:
            if cancel():
                proc.kill()
                raise Cancelled()
            time.sleep(0.2)
    finally:
        try:
            proc.stdout.close()
        except Exception:
            pass
        proc.wait()
        th.join(2)
    return events


def build_segments(duration, levels, scenes, target_sec, min_len, max_len,
                   use_audio, use_scene, cancel, progress):
    step = 0.5
    n = max(2, int(duration / step) + 1)
    audio_bins = [0.0] * n
    if use_audio and levels:
        for i, v in enumerate(levels):
            if i >= n:
                break
            audio_bins[i] = v
        na = normalize_db(audio_bins)
    else:
        na = [0.0] * n

    scene_bins = [0.0] * n
    if use_scene and scenes:
        for t, sc in scenes:
            idx = int(t / step)
            if 0 <= idx < n:
                scene_bins[idx] += sc
        ns = normalize_val(scene_bins)
    else:
        ns = [0.0] * n

    w_a = 1.0 if (use_audio and levels) else 0.0
    w_s = 1.0 if (use_scene and scenes) else 0.0
    if w_a == 0 and w_s == 0:
        comb = [0.5] * n
        if levels:
            comb = normalize_db(audio_bins)
    else:
        total_w = w_a + w_s
        comb = [(w_a * na[i] + w_s * ns[i]) / total_w for i in range(n)]
    comb = smooth(comb, 2)

    guard = int(2.0 / step)
    used = [False] * n
    for i in range(min(guard, n)):
        used[i] = True
    for i in range(max(0, n - guard), n):
        used[i] = True
    segments = []
    total = 0.0
    iterations = 0
    while total < target_sec - 1.0 and iterations < 2000:
        iterations += 1
        if cancel():
            raise Cancelled()
        best_i = -1
        best_s = -1.0
        for i in range(n):
            if used[i]:
                continue
            if comb[i] > best_s:
                best_s = comb[i]
                best_i = i
        if best_i < 0:
            break
        if best_s < 0.05 and total > 0:
            break
        left = best_i
        while left - 1 >= 0 and not used[left - 1]:
            left -= 1
        right = best_i
        while right + 1 < n and not used[right + 1]:
            right += 1
        run_start = left * step
        run_end = min(duration - 0.2, (right + 1) * step)
        run_len = run_end - run_start
        remaining = target_sec - total
        length = min(max_len, max(min_len, (min_len + max_len) / 2.0))
        if remaining < length:
            length = max(min_len, remaining)
        length = min(length, run_len, duration - 0.5)
        if length < max(3.0, min_len * 0.6):
            for i in range(left, right + 1):
                used[i] = True
            continue
        start = best_i * step - length / 2.0
        start = max(run_start, min(start, run_end - length))
        start = snap_start(comb, start, length, step, run_start, run_end - length)
        end = start + length
        lo = int(start / step)
        hi = int(math.ceil(end / step))
        for i in range(max(0, lo), min(n, hi + 1)):
            used[i] = True
        segments.append({"start": start, "end": end, "score": best_s})
        total += end - start
        progress(min(1.0, total / target_sec))

    segments.sort(key=lambda s: s["start"])
    return segments


def snap_start(comb, start, length, step, lo_bound, hi_bound):
    if hi_bound < lo_bound:
        return lo_bound
    base = int(start / step)
    span = int(4.0 / step)
    lo = max(0, base - span, int(lo_bound / step))
    hi = min(len(comb) - 1, base + span, int(hi_bound / step))
    best = min(max(base, lo), hi)
    best_v = comb[best]
    for i in range(lo, hi + 1):
        if comb[i] < best_v:
            best_v = comb[i]
            best = i
    return max(lo_bound, min(best * step, hi_bound))


def even(v):
    v = int(round(v))
    return v - (v % 2)


def crop_rect(info, crop):
    W, H = info["width"], info["height"]
    left = max(0, int(crop.get("left", 0)))
    top = max(0, int(crop.get("top", 0)))
    right = max(0, int(crop.get("right", 0)))
    bottom = max(0, int(crop.get("bottom", 0)))
    w = even(W - left - right)
    h = even(H - top - bottom)
    if w < 32 or h < 32:
        return None
    x = even(left)
    y = even(top)
    if x + w > W:
        w = even(W - x)
    if y + h > H:
        h = even(H - y)
    return x, y, w, h


def build_vf(rect, target_w, target_h):
    parts = []
    if rect and rect[2] >= 32 and rect[3] >= 32:
        parts.append(f"crop={rect[2]}:{rect[3]}:{rect[0]}:{rect[1]}")
    parts.append(f"scale={target_w}:{target_h}:flags=lanczos")
    parts.append("setsar=1")
    return ",".join(parts)


def run_progress(cmd, on_time, cancel, cwd=None):
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, encoding="utf-8", errors="replace",
                            creationflags=CREATE_NO_WINDOW, cwd=cwd)
    err_lines = []

    def pump():
        for line in proc.stderr:
            err_lines.append(line)
            if len(err_lines) > 400:
                del err_lines[:200]

    th = threading.Thread(target=pump, daemon=True)
    th.start()
    try:
        for line in proc.stdout:
            if cancel():
                proc.kill()
                raise Cancelled()
            line = line.strip()
            if line.startswith("out_time_us="):
                try:
                    on_time(int(line.split("=", 1)[1]) / 1e6)
                except ValueError:
                    pass
            elif line.startswith("out_time_ms="):
                try:
                    on_time(int(line.split("=", 1)[1]) / 1e6)
                except ValueError:
                    pass
    finally:
        try:
            proc.stdout.close()
        except Exception:
            pass
        proc.wait()
        th.join(1)
    return proc.returncode, "".join(err_lines)


def detect_nvenc():
    try:
        res = run([FFMPEG, "-hide_banner", "-encoders"])
        text = res.stdout.decode("utf-8", "replace")
        return "h264_nvenc" in text
    except Exception:
        return False


def encoder_args(use_nvenc, quality="balanced"):
    if use_nvenc:
        preset = {"fast": "p3", "balanced": "p5", "quality": "p7"}.get(quality, "p5")
        return ["-c:v", "h264_nvenc", "-preset", preset, "-rc", "vbr",
                "-cq", "21", "-b:v", "0", "-profile:v", "high"]
    preset = {"fast": "veryfast", "balanced": "faster", "quality": "medium"}.get(quality, "faster")
    return ["-c:v", "libx264", "-preset", preset, "-crf", "20", "-profile:v", "high"]


def concat_file_lines(paths):
    out = []
    for p in paths:
        q = p.replace("\\", "/").replace("'", "'\\''")
        out.append("file '" + q + "'")
    return "\n".join(out) + "\n"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(tr("app_title"))
        self.geometry("1180x860")
        self.minsize(1040, 760)
        self.configure(bg="#f3f4f6")

        self.video = None
        self.info = None
        self.segments = []
        self.selected = set()
        self.q = queue.Queue()
        self.worker = None
        self._cancel = False
        self.current_proc = None
        self.preview_img = None
        self.lang = "ru"
        self.preset_key = "none"
        self.var_lang_sel = tk.StringVar(value=lang_name(self.lang))

        self.var_video = tk.StringVar(value="")
        self.var_meta = tk.StringVar(value="")
        self.var_target = tk.StringVar(value="25")
        self.var_min = tk.StringVar(value="20")
        self.var_max = tk.StringVar(value="40")
        self.var_audio = tk.BooleanVar(value=True)
        self.var_scene = tk.BooleanVar(value=True)
        self.var_fast = tk.BooleanVar(value=False)
        self.var_intro = tk.StringVar(value="")
        self.var_music = tk.StringVar(value="")
        self.var_music_vol = tk.StringVar(value="12")
        self.var_preset = tk.StringVar(value="")
        self.var_l = tk.StringVar(value="0")
        self.var_t = tk.StringVar(value="0")
        self.var_r = tk.StringVar(value="0")
        self.var_b = tk.StringVar(value="0")
        self.var_status = tk.StringVar(value="")
        self.var_total = tk.StringVar(value="")

        self.load_settings()
        self._build_ui()
        self.restore_state()
        self.after(120, self.poll)

        if not FFMPEG or not FFPROBE:
            self.set_status(tr("status_no_ffmpeg"))
            messagebox.showwarning(
                tr("err_no_ffmpeg_short"),
                tr("err_no_ffmpeg_long")
                + os.path.join(APP_DIR, "ffmpeg"))
        else:
            threading.Thread(target=self._warmup, daemon=True).start()

    def _warmup(self):
        self.nvenc = detect_nvenc()
        self.post("nvenc", self.nvenc)

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        self.configure(bg=BG)
        self.option_add("*TCombobox*Listbox.background", CARD2)
        self.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

        style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 9), borderwidth=0)
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("TButton", background=CARD2, foreground=TEXT, padding=(12, 7), relief="flat")
        style.map("TButton",
                  background=[("active", "#2f3644"), ("pressed", "#2a303c"), ("disabled", "#1d222b")],
                  foreground=[("disabled", "#666e7d")])
        style.configure("Accent.TButton", background=ACCENT, foreground="#ffffff",
                        padding=(20, 9), font=("Segoe UI Semibold", 10))
        style.map("Accent.TButton",
                  background=[("active", ACCENT2), ("pressed", "#6a4ae6"), ("disabled", "#3b3358")],
                  foreground=[("disabled", "#8f889f")])
        style.configure("Ghost.TButton", background=CARD2, foreground="#c2c9d8", padding=(9, 5))
        style.map("Ghost.TButton", background=[("active", "#313849"), ("pressed", "#2a3140")],
                  foreground=[("active", TEXT), ("disabled", "#5b6270")])
        style.configure("TSpinbox", fieldbackground=CARD2, background=CARD2, foreground=TEXT,
                        arrowcolor=MUTED, insertcolor=TEXT, bordercolor=STROKE, padding=4)
        style.map("TSpinbox", bordercolor=[("focus", ACCENT)], arrowcolor=[("active", TEXT)])
        style.configure("TEntry", fieldbackground=CARD2, foreground=TEXT, bordercolor=STROKE,
                        insertcolor=TEXT, padding=6)
        style.map("TEntry", bordercolor=[("focus", ACCENT)])
        style.configure("TCheckbutton", background=CARD, foreground=TEXT, indicatorcolor=CARD2,
                        indicatormargin=(0, 4, 7, 4), padding=(0, 3))
        style.map("TCheckbutton", background=[("active", CARD)],
                  indicatorcolor=[("selected", ACCENT), ("active", ACCENT2)],
                  foreground=[("disabled", MUTED)])
        style.layout("Toggle.TCheckbutton", [
            ("Toolbutton.border", {"children": [
                ("Toolbutton.padding", {"children": [
                    ("Toolbutton.label", {"sticky": "nswe"})]})]})])
        style.configure("Toggle.TCheckbutton", background=CARD2, foreground="#9aa3b4",
                        padding=(11, 6), font=("Segoe UI", 9), anchor="center")
        style.map("Toggle.TCheckbutton",
                  background=[("selected", "#3a2f70"), ("active", "#2f3644")],
                  foreground=[("selected", "#cfc4ff"), ("active", TEXT)])
        style.configure("TCombobox", fieldbackground=CARD2, background=CARD2, foreground=TEXT,
                        arrowcolor=MUTED, bordercolor=STROKE, padding=4)
        style.map("TCombobox", fieldbackground=[("readonly", CARD2)],
                  foreground=[("readonly", TEXT)], bordercolor=[("focus", ACCENT)])
        style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                        rowheight=28, borderwidth=0)
        style.map("Treeview", background=[("selected", "#2c3350")], foreground=[("selected", TEXT)])
        style.configure("Treeview.Heading", background=CARD2, foreground=MUTED,
                        font=("Segoe UI Semibold", 8), relief="flat", padding=(6, 7))
        style.map("Treeview.Heading", background=[("active", CARD2)])
        style.configure("Vertical.TScrollbar", background=CARD2, troughcolor=CARD,
                        bordercolor=CARD, arrowcolor=MUTED, lightcolor=CARD2,
                        darkcolor=CARD2, width=11)
        style.map("Vertical.TScrollbar", background=[("active", "#3a4252")])
        style.configure("Accent.Horizontal.TProgressbar", background=ACCENT, troughcolor=CARD2,
                        bordercolor=CARD2, lightcolor=ACCENT, darkcolor=ACCENT, thickness=8)

        head = tk.Frame(self, bg=BG2)
        head.pack(fill="x", side="top")
        hin = tk.Frame(head, bg=BG2)
        hin.pack(fill="x", padx=18, pady=12)
        tk.Label(hin, text="GameHighlights", bg=BG2, fg=TEXT,
                 font=("Segoe UI Semibold", 17)).pack(side="left")
        tk.Label(hin, text="   " + tr("subtitle"), bg=BG2, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left", pady=(7, 0))
        self.chip_nvenc = tk.Label(hin, text=tr("chip_nvenc_check"), bg=CARD2, fg=MUTED,
                                   font=("Segoe UI Semibold", 8), padx=10, pady=4)
        self.chip_nvenc.pack(side="right")
        self.chip_ffmpeg = tk.Label(hin, text="ffmpeg", bg=OK_BG, fg=OK_FG,
                                    font=("Segoe UI Semibold", 8), padx=10, pady=4)
        self.chip_ffmpeg.pack(side="right", padx=(0, 8))
        self.langcb = ttk.Combobox(hin, width=11, state="readonly",
                                   textvariable=self.var_lang_sel,
                                   values=[name for code, name in LANGUAGES])
        self.langcb.pack(side="right", padx=(0, 8))
        self.langcb.bind("<<ComboboxSelected>>", self.on_lang_change)
        tk.Frame(self, bg=STROKE, height=1).pack(fill="x", side="top")

        bar = tk.Frame(self, bg=BG2)
        bar.pack(fill="x", side="bottom")
        tk.Frame(bar, bg=STROKE, height=1).pack(fill="x")
        bin_ = tk.Frame(bar, bg=BG2)
        bin_.pack(fill="x", padx=18, pady=12)
        self.pbar = ttk.Progressbar(bin_, style="Accent.Horizontal.TProgressbar", maximum=100)
        self.pbar.pack(fill="x")
        rowb = tk.Frame(bin_, bg=BG2)
        rowb.pack(fill="x", pady=(10, 0))
        tk.Label(rowb, textvariable=self.var_status, bg=BG2, fg=MUTED,
                 font=("Segoe UI", 9), anchor="w").pack(side="left", fill="x", expand=True)
        self.btn_render = ttk.Button(rowb, text=tr("btn_render"), style="Accent.TButton",
                                     command=self.start_render)
        self.btn_render.pack(side="right")
        self.btn_analyze = ttk.Button(rowb, text=tr("btn_analyze"), command=self.start_analyze)
        self.btn_analyze.pack(side="right", padx=8)
        self.btn_cancel = ttk.Button(rowb, text=tr("btn_stop"), style="Ghost.TButton",
                                     command=self.cancel_work, state="disabled")
        self.btn_cancel.pack(side="right")

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=14)
        body.grid_columnconfigure(0, weight=5)
        body.grid_columnconfigure(1, weight=4)
        body.grid_rowconfigure(0, weight=1)
        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

        def card(parent, num, title):
            outer = tk.Frame(parent, bg=CARD, highlightthickness=1, highlightbackground=STROKE)
            outer.pack(fill="x", pady=(0, 10))
            tk.Label(outer, text=num + "    " + title, bg=CARD, fg=ACCENT,
                     font=("Segoe UI Semibold", 8)).pack(anchor="w", padx=14, pady=(9, 0))
            inner = tk.Frame(outer, bg=CARD)
            inner.pack(fill="x", padx=14, pady=(7, 10))
            return inner

        def field(parent, label, var, lo, hi, width=6):
            box = tk.Frame(parent, bg=CARD)
            tk.Label(box, text=label, bg=CARD, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")
            ttk.Spinbox(box, from_=lo, to=hi, width=width, textvariable=var).pack(anchor="w", pady=(3, 0))
            return box

        c1 = card(left, "1", tr("card_video"))
        r1 = tk.Frame(c1, bg=CARD)
        r1.pack(fill="x")
        ttk.Button(r1, text=tr("btn_choose_video"), command=self.choose_video).pack(side="left")
        tk.Label(r1, textvariable=self.var_video, bg=CARD, fg=TEXT,
                 font=("Segoe UI Semibold", 9), anchor="w").pack(side="left", padx=10, fill="x", expand=True)
        ttk.Button(r1, text=tr("btn_open_out"), style="Ghost.TButton",
                   command=self.open_output).pack(side="right")
        tk.Label(c1, textvariable=self.var_meta, bg=CARD, fg=MUTED,
                 font=("Segoe UI", 8), anchor="w").pack(fill="x", pady=(7, 0))

        c2 = card(left, "2", tr("card_search"))
        g2 = tk.Frame(c2, bg=CARD)
        g2.pack(fill="x")
        field(g2, tr("dur_min"), self.var_target, 1, 600).pack(side="left")
        field(g2, tr("clip_from"), self.var_min, 5, 180).pack(side="left", padx=(14, 0))
        field(g2, tr("clip_to"), self.var_max, 5, 300).pack(side="left", padx=(10, 0))
        f2 = tk.Frame(c2, bg=CARD)
        f2.pack(fill="x", pady=(10, 0))
        ttk.Checkbutton(f2, text=tr("cb_audio"), variable=self.var_audio, style="Toggle.TCheckbutton").pack(side="left")
        ttk.Checkbutton(f2, text=tr("cb_scene"), variable=self.var_scene, style="Toggle.TCheckbutton").pack(side="left", padx=8)
        ttk.Checkbutton(f2, text=tr("cb_fast"), variable=self.var_fast, style="Toggle.TCheckbutton").pack(side="left")

        c3 = card(left, "3", tr("card_crop"))
        top3 = tk.Frame(c3, bg=CARD)
        top3.pack(fill="x")
        self.var_preset.set(tr("preset_" + self.preset_key))
        cbp = ttk.Combobox(top3, width=28, state="readonly", textvariable=self.var_preset,
                          values=[tr("preset_" + k) for k in PRESET_KEYS])
        cbp.pack(side="left")
        cbp.bind("<<ComboboxSelected>>", self.on_preset_select)
        ttk.Button(top3, text=tr("btn_preview"), style="Ghost.TButton",
                   command=self.preview_frame).pack(side="left", padx=(8, 0))
        ttk.Button(top3, text=tr("btn_reset"), style="Ghost.TButton",
                   command=self.reset_crop).pack(side="left", padx=4)

        bot3 = tk.Frame(c3, bg=CARD)
        bot3.pack(fill="x", pady=(10, 0))
        g3 = tk.Frame(bot3, bg=CARD)
        g3.pack(side="left", anchor="n")
        field(g3, tr("crop_left"), self.var_l, 0, 9999, 5).pack(side="left")
        field(g3, tr("crop_top"), self.var_t, 0, 9999, 5).pack(side="left", padx=(8, 0))
        field(g3, tr("crop_right"), self.var_r, 0, 9999, 5).pack(side="left", padx=(8, 0))
        field(g3, tr("crop_bottom"), self.var_b, 0, 9999, 5).pack(side="left", padx=(8, 0))
        pv = tk.Frame(bot3, bg="#0d0f14", width=202, height=114,
                      highlightthickness=1, highlightbackground=STROKE)
        pv.pack(side="right", anchor="n")
        pv.pack_propagate(False)
        self.lbl_preview = tk.Label(pv, bg="#0d0f14", fg="#4b5464", bd=0,
                                    font=("Segoe UI", 8), text=tr("no_frame"))
        self.lbl_preview.pack(fill="both", expand=True)

        c4 = card(left, "4", tr("card_extra"))
        ra = tk.Frame(c4, bg=CARD)
        ra.pack(fill="x")
        tk.Label(ra, text=tr("lbl_intro"), bg=CARD, fg=MUTED, font=("Segoe UI", 8),
                 width=11, anchor="w").pack(side="left")
        ttk.Entry(ra, textvariable=self.var_intro).pack(side="left", fill="x", expand=True)
        ttk.Button(ra, text="…", style="Ghost.TButton", width=3,
                   command=self.choose_intro).pack(side="left", padx=(6, 0))
        ttk.Button(ra, text="×", style="Ghost.TButton", width=3,
                   command=lambda: self.var_intro.set("")).pack(side="left", padx=(4, 0))
        rb = tk.Frame(c4, bg=CARD)
        rb.pack(fill="x", pady=(8, 0))
        tk.Label(rb, text=tr("lbl_music"), bg=CARD, fg=MUTED, font=("Segoe UI", 8),
                 width=11, anchor="w").pack(side="left")
        ttk.Entry(rb, textvariable=self.var_music).pack(side="left", fill="x", expand=True)
        ttk.Button(rb, text="…", style="Ghost.TButton", width=3,
                   command=self.choose_music).pack(side="left", padx=(6, 0))
        ttk.Button(rb, text="×", style="Ghost.TButton", width=3,
                   command=lambda: self.var_music.set("")).pack(side="left", padx=(4, 0))
        tk.Label(rb, text=tr("lbl_volume"), bg=CARD, fg=MUTED, font=("Segoe UI", 8)).pack(side="left", padx=(10, 0))
        ttk.Spinbox(rb, from_=0, to=100, width=4, textvariable=self.var_music_vol).pack(side="left", padx=4)
        tk.Label(rb, text="%", bg=CARD, fg=MUTED, font=("Segoe UI", 8)).pack(side="left")

        ch = tk.Frame(left, bg=CARD, highlightthickness=1, highlightbackground=STROKE)
        ch.pack(fill="both", expand=True)
        tk.Label(ch, text=tr("card_hint"), bg=CARD, fg=ACCENT,
                 font=("Segoe UI Semibold", 8)).pack(anchor="w", padx=14, pady=(11, 4))
        tips = tr("hint")
        tk.Label(ch, text=tips, bg=CARD, fg=MUTED, font=("Segoe UI", 8),
                 justify="left", anchor="nw").pack(fill="both", expand=True, padx=14, pady=(0, 12))

        rc = tk.Frame(right, bg=CARD, highlightthickness=1, highlightbackground=STROKE)
        rc.pack(fill="both", expand=True)
        hr = tk.Frame(rc, bg=CARD)
        hr.pack(fill="x", padx=14, pady=(11, 0))
        tk.Label(hr, text=tr("card_moments"), bg=CARD, fg=ACCENT,
                 font=("Segoe UI Semibold", 8)).pack(side="left")
        tk.Label(hr, text=tr("moments_hint"), bg=CARD, fg=MUTED,
                 font=("Segoe UI", 7)).pack(side="right")
        tk.Label(rc, textvariable=self.var_total, bg=CARD, fg=TEXT,
                 font=("Segoe UI Semibold", 9), anchor="w").pack(fill="x", padx=14, pady=(6, 8))
        lw = tk.Frame(rc, bg=CARD)
        lw.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        cols = ("n", "start", "end", "dur", "score", "inc")
        self.tree = ttk.Treeview(lw, columns=cols, show="headings")
        heads = {"n": (tr("col_n"), 40), "start": (tr("col_start"), 78),
                 "end": (tr("col_end"), 78), "dur": (tr("col_dur"), 66),
                 "score": (tr("col_score"), 66), "inc": ("✓", 38)}
        for c in cols:
            self.tree.heading(c, text=heads[c][0])
            self.tree.column(c, width=heads[c][1], anchor="center" if c != "score" else "w",
                             stretch=(c in ("start", "end")))
        vsb = ttk.Scrollbar(lw, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        self.tree.tag_configure("off", foreground="#6b7280")
        self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<Double-1>", self.on_tree_double)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def post(self, kind, payload=None):
        self.q.put((kind, payload))

    def poll(self):
        try:
            while True:
                kind, payload = self.q.get_nowait()
                self.handle(kind, payload)
        except queue.Empty:
            pass
        self.after(120, self.poll)

    def handle(self, kind, payload):
        if kind == "status":
            self.var_status.set(payload)
        elif kind == "progress":
            self.pbar["value"] = max(0, min(100, payload * 100))
        elif kind == "info":
            self.info = payload
            self.var_meta.set(f"{payload['width']}x{payload['height']}, "
                              f"{payload['fps']:.0f} fps, {fmt_tc(payload['duration'])}"
                              + ("" if payload["has_audio"] else tr("meta_no_audio")))
        elif kind == "segments":
            self.segments = payload
            self.selected = set(range(len(payload)))
            self.refresh_tree()
        elif kind == "done_analyze":
            self.finish_work(tr("status_done_analyze"))
            self.pbar["value"] = 100
        elif kind == "done_render":
            self.finish_work(tr("done_prefix") + payload)
            self.pbar["value"] = 100
        elif kind == "error":
            self.finish_work(tr("err_title"))
            messagebox.showerror(tr("err_title"), payload)
        elif kind == "nvenc":
            self.nvenc_ok = payload
            self.update_chip()

    def update_chip(self):
        ok = getattr(self, "nvenc_ok", None)
        if ok is None:
            self.chip_nvenc.configure(text=tr("chip_nvenc_check"), bg=CARD2, fg=MUTED)
        elif ok:
            self.chip_nvenc.configure(text="NVENC", bg=OK_BG, fg=OK_FG)
        else:
            self.chip_nvenc.configure(text="CPU", bg=CARD2, fg=MUTED)

    def on_lang_change(self, event=None):
        name = self.var_lang_sel.get()
        for code, label in LANGUAGES:
            if label == name:
                self.set_language(code)
                return
        self.var_lang_sel.set(lang_name(self.lang))

    def set_language(self, code):
        if code == self.lang:
            return
        if self.worker:
            messagebox.showinfo(tr("err_title"), tr("lang_busy"))
            self.var_lang_sel.set(lang_name(self.lang))
            return
        global LANG
        self.lang = code
        LANG = code
        self.save_settings()
        for w in list(self.winfo_children()):
            w.destroy()
        self._build_ui()
        self.var_lang_sel.set(lang_name(code))
        self.restore_state()

    def restore_state(self):
        self.title(tr("app_title"))
        self.var_lang_sel.set(lang_name(self.lang))
        if self.video:
            self.var_video.set(os.path.basename(self.video))
        else:
            self.var_video.set(tr("no_video"))
        if self.info:
            self.var_meta.set(f"{self.info['width']}x{self.info['height']}, "
                              f"{self.info['fps']:.0f} fps, {fmt_tc(self.info['duration'])}"
                              + ("" if self.info["has_audio"] else tr("meta_no_audio")))
        else:
            self.var_meta.set("")
        if self.segments:
            self.refresh_tree()
        else:
            self.var_total.set(tr("no_moments"))
        if not self.worker:
            self.var_status.set(tr("status_ready"))
        self.update_chip()

    def finish_work(self, text):
        self.var_status.set(text)
        self.btn_analyze.configure(state="normal")
        self.btn_render.configure(state="normal")
        self.btn_cancel.configure(state="disabled")
        self.worker = None
        self._cancel = False

    def set_status(self, text):
        self.var_status.set(text)

    def choose_video(self):
        path = filedialog.askopenfilename(
            title=tr("fd_choose_video"),
            filetypes=[(tr("fd_video"), "*.mp4 *.mkv *.mov *.avi *.webm *.ts *.m4v *.flv *.wmv"),
                       (tr("fd_files_all"), "*.*")])
        if not path:
            return
        self.video = path
        self.var_video.set(os.path.basename(path))
        self.segments = []
        self.selected = set()
        self.refresh_tree()
        self.set_status(tr("status_reading"))
        try:
            info = probe(path)
            self.info = info
            self.var_meta.set(f"{info['width']}x{info['height']}, {info['fps']:.0f} fps, "
                              f"{fmt_tc(info['duration'])}" + ("" if info["has_audio"] else tr("meta_no_audio")))
            self.var_total.set(tr("sum_source_dur") + fmt_tc(info["duration"]))
            self.set_status(tr("status_file_ready"))
            self.apply_preset(None, silent=True)
        except Exception as e:
            self.var_meta.set("")
            self.set_status(tr("status_read_fail"))
            messagebox.showerror(tr("err_title"), str(e))

    def choose_intro(self):
        p = filedialog.askopenfilename(title=tr("fd_intro"),
                                       filetypes=[(tr("fd_video"), "*.mp4 *.mkv *.mov *.avi *.webm"), (tr("fd_files_all"), "*.*")])
        if p:
            self.var_intro.set(p)

    def choose_music(self):
        p = filedialog.askopenfilename(title=tr("fd_music"),
                                       filetypes=[(tr("fd_audio"), "*.mp3 *.m4a *.aac *.wav *.flac *.ogg *.opus"),
                                                  (tr("fd_files_all"), "*.*")])
        if p:
            self.var_music.set(p)

    def open_output(self):
        os.makedirs(OUT_DIR, exist_ok=True)
        try:
            os.startfile(OUT_DIR)
        except Exception:
            pass

    def on_preset_select(self, event=None):
        label = self.var_preset.get()
        for k in PRESET_KEYS:
            if tr("preset_" + k) == label:
                self.preset_key = k
                break
        self.apply_preset()

    def apply_preset(self, event=None, silent=False):
        if not self.info:
            if not silent:
                messagebox.showinfo(tr("warn_need_video"), tr("warn_preset"))
            return
        name = self.preset_key
        W, H = self.info["width"], self.info["height"]
        l = t = r = b = 0
        if name == "169":
            target_h = even(W * 9 / 16)
            if target_h <= H:
                b = even((H - target_h) / 2)
                t = even(H - target_h - b)
            else:
                target_w = even(H * 16 / 9)
                l = even((W - target_w) / 2)
                r = even(W - target_w - l)
        elif name == "916":
            target_w = even(H * 9 / 16)
            if target_w <= W:
                l = even((W - target_w) / 2)
                r = even(W - target_w - l)
            else:
                target_h = even(W * 16 / 9)
                t = even((H - target_h) / 2)
                b = even(H - target_h - t)
        elif name == "11":
            side = even(min(W, H))
            l = even((W - side) / 2)
            r = even(W - side - l)
            t = even((H - side) / 2)
            b = even(H - side - t)
        self.var_l.set(str(l))
        self.var_t.set(str(t))
        self.var_r.set(str(r))
        self.var_b.set(str(b))

    def on_manual_crop(self):
        if self.preset_key != "manual":
            self.preset_key = "manual"
            self.var_preset.set(tr("preset_manual"))

    def reset_crop(self):
        self.preset_key = "none"
        self.var_preset.set(tr("preset_none"))
        for v in (self.var_l, self.var_t, self.var_r, self.var_b):
            v.set("0")

    def crop_values(self):
        def g(v):
            try:
                return max(0, int(float(v.get())))
            except ValueError:
                return 0
        return {"left": g(self.var_l), "top": g(self.var_t),
                "right": g(self.var_r), "bottom": g(self.var_b)}

    def preview_frame(self):
        if not self.video or not self.info:
            messagebox.showinfo(tr("warn_need_video"), tr("msg_choose_video_first"))
            return
        t = 0.0
        if self.segments and self.selected:
            t = self.segments[min(self.selected)]["start"] + 1.0
        crop = self.crop_values()
        rect = crop_rect(self.info, crop)
        vf = []
        if rect:
            vf.append(f"crop={rect[2]}:{rect[3]}:{rect[0]}:{rect[1]}")
        vf.append("scale=200:112:force_original_aspect_ratio=decrease")
        vf.append("pad=200:112:(ow-iw)/2:(oh-ih)/2:color=0x0d0f14")
        vf.append("setsar=1")
        out = os.path.join(JOBS_DIR, "preview.png")
        os.makedirs(JOBS_DIR, exist_ok=True)
        cmd = [FFMPEG, "-v", "error", "-nostdin", "-y", "-ss", f"{t:.2f}", "-i", self.video,
               "-frames:v", "1", "-vf", ",".join(vf), out]
        try:
            run(cmd, timeout=60)
            self.preview_img = tk.PhotoImage(file=out)
            self.lbl_preview.configure(image=self.preview_img, text="")
        except Exception as e:
            messagebox.showerror(tr("err_title"), str(e))

    def on_tree_click(self, event):
        item = self.tree.identify_row(event.y)
        col = self.tree.identify_column(event.x)
        if not item:
            return
        if col == "#6":
            idx = int(self.tree.item(item, "values")[0]) - 1
            if idx in self.selected:
                self.selected.discard(idx)
            else:
                self.selected.add(idx)
            self.refresh_tree()

    def on_tree_double(self, event):
        item = self.tree.identify_row(event.y)
        if not item:
            return
        idx = int(self.tree.item(item, "values")[0]) - 1
        seg = self.segments[idx]
        dlg = tk.Toplevel(self)
        dlg.title(tr("dlg_bounds"))
        dlg.geometry("300x150")
        dlg.transient(self)
        dlg.grab_set()
        v_start = tk.StringVar(value=f"{seg['start']:.1f}")
        v_end = tk.StringVar(value=f"{seg['end']:.1f}")
        ttk.Label(dlg, text=tr("lbl_start_sec")).grid(row=0, column=0, padx=12, pady=(14, 6), sticky="w")
        ttk.Entry(dlg, textvariable=v_start, width=12).grid(row=0, column=1, padx=8, pady=(14, 6))
        ttk.Label(dlg, text=tr("lbl_end_sec")).grid(row=1, column=0, padx=12, pady=6, sticky="w")
        ttk.Entry(dlg, textvariable=v_end, width=12).grid(row=1, column=1, padx=8, pady=6)

        def ok():
            try:
                s = max(0.0, float(v_start.get().replace(",", ".")))
                e = min(self.info["duration"], float(v_end.get().replace(",", ".")))
            except ValueError:
                messagebox.showerror(tr("err_title"), tr("err_numbers_short"), parent=dlg)
                return
            if e - s < 1.0:
                messagebox.showerror(tr("err_title"), tr("err_end_gt_start"), parent=dlg)
                return
            self.segments[idx]["start"] = s
            self.segments[idx]["end"] = e
            self.refresh_tree()
            dlg.destroy()

        ttk.Button(dlg, text=tr("btn_save"), command=ok).grid(row=2, column=0, columnspan=2, pady=12)

    def on_tree_select(self, event=None):
        sel = self.tree.selection()
        if not sel or not self.info:
            return
        idx = int(self.tree.item(sel[0], "values")[0]) - 1
        seg = self.segments[idx]
        crop = self.crop_values()
        rect = crop_rect(self.info, crop)
        vf = []
        if rect:
            vf.append(f"crop={rect[2]}:{rect[3]}:{rect[0]}:{rect[1]}")
        vf.append("scale=200:112:force_original_aspect_ratio=decrease")
        vf.append("pad=200:112:(ow-iw)/2:(oh-ih)/2:color=0x0d0f14")
        out = os.path.join(JOBS_DIR, "preview.png")
        os.makedirs(JOBS_DIR, exist_ok=True)
        cmd = [FFMPEG, "-v", "error", "-nostdin", "-y", "-ss", f"{seg['start'] + 0.5:.2f}",
               "-i", self.video, "-frames:v", "1", "-vf", ",".join(vf), out]
        try:
            run(cmd, timeout=45)
            self.preview_img = tk.PhotoImage(file=out)
            self.lbl_preview.configure(image=self.preview_img, text="")
        except Exception:
            pass

    def refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        total = 0.0
        for i, seg in enumerate(self.segments):
            dur = seg["end"] - seg["start"]
            if i in self.selected:
                total += dur
            self.tree.insert("", "end", values=(
                i + 1,
                fmt_tc(seg["start"]),
                fmt_tc(seg["end"]),
                f"{dur:.1f} {tr('unit_s')}",
                f"{seg['score']:.2f}",
                "✓" if i in self.selected else "—",
            ), tags=() if i in self.selected else ("off",))
        try:
            target = float(self.var_target.get()) * 60
        except ValueError:
            target = 0
        if self.segments:
            self.var_total.set(tr("sum_selected", a=fmt_tc(total, short=True),
                                  b=fmt_tc(target, short=True),
                                  n=len(self.selected), m=len(self.segments)))

    def start_analyze(self):
        if self.worker:
            return
        if not self.video:
            messagebox.showinfo(tr("warn_need_video"), tr("msg_choose_video_first"))
            return
        if not FFMPEG:
            messagebox.showerror(tr("err_no_ffmpeg_short"), tr("msg_no_ffmpeg_put"))
            return
        try:
            target_min = float(self.var_target.get())
            min_len = float(self.var_min.get())
            max_len = float(self.var_max.get())
        except ValueError:
            messagebox.showerror(tr("err_title"), tr("err_numbers"))
            return
        if min_len >= max_len:
            messagebox.showerror(tr("err_title"), tr("err_clip_order"))
            return
        self._cancel = False
        self.btn_analyze.configure(state="disabled")
        self.btn_render.configure(state="disabled")
        self.btn_cancel.configure(state="normal")
        self.pbar["value"] = 0
        opts = {
            "target_sec": target_min * 60,
            "min_len": max(3.0, min_len),
            "max_len": max(min_len + 1, max_len),
            "use_audio": self.var_audio.get(),
            "use_scene": self.var_scene.get(),
        }
        self.worker = threading.Thread(target=self.analyze_worker, args=(opts,), daemon=True)
        self.worker.start()

    def analyze_worker(self, opts):
        try:
            info = probe(self.video)
            self.post("info", info)
            levels = []
            scenes = []
            if opts["use_audio"] and info["has_audio"]:
                self.post("status", tr("status_analyzing_audio"))
                levels = extract_audio_levels(
                    self.video, info["duration"], lambda: self._cancel,
                    lambda f: self.post("progress", f * 0.45))
            if opts["use_scene"]:
                self.post("status", tr("status_analyzing_scene"))
                scenes = extract_scene_events(
                    self.video, info["duration"], lambda: self._cancel,
                    lambda f: self.post("progress", 0.45 + f * 0.45))
            self.post("status", tr("status_selecting"))
            segs = build_segments(info["duration"], levels, scenes,
                                  opts["target_sec"], opts["min_len"], opts["max_len"],
                                  opts["use_audio"], opts["use_scene"],
                                  lambda: self._cancel,
                                  lambda f: self.post("progress", 0.9 + f * 0.1))
            if not segs:
                self.post("error", tr("err_nothing_found"))
                return
            self.post("segments", segs)
            self.post("done_analyze", None)
        except Cancelled:
            self.post("status", tr("status_stopped"))
            self.post("done_analyze", None)
        except Exception:
            self.post("error", traceback.format_exc(limit=3))

    def cancel_work(self):
        self._cancel = True
        self.btn_cancel.configure(state="disabled")
        self.set_status(tr("status_stopping"))

    def start_render(self):
        if self.worker:
            return
        if not self.segments or not self.selected:
            messagebox.showinfo(tr("err_no_moments"), tr("msg_no_moments"))
            return
        segs = [self.segments[i] for i in sorted(self.selected)]
        crop = self.crop_values()
        if any(crop.values()) and self.var_fast.get():
            if not messagebox.askyesno(tr("q_fast_title"), tr("q_fast_text")):
                return
            self.var_fast.set(False)
        out = filedialog.asksaveasfilename(
            title=tr("fd_save"), defaultextension=".mp4",
            initialdir=OUT_DIR,
            initialfile=os.path.splitext(os.path.basename(self.video))[0] + "_highlights.mp4",
            filetypes=[("MP4", "*.mp4")])
        if not out:
            return
        try:
            vol = max(0, min(100, int(float(self.var_music_vol.get())))) / 100.0
        except ValueError:
            vol = 0.12
        opts = {
            "segments": segs,
            "crop": crop,
            "intro": self.var_intro.get().strip() or None,
            "music": self.var_music.get().strip() or None,
            "music_vol": vol,
            "fast": self.var_fast.get(),
            "out": out,
        }
        self._cancel = False
        self.btn_analyze.configure(state="disabled")
        self.btn_render.configure(state="disabled")
        self.btn_cancel.configure(state="normal")
        self.pbar["value"] = 0
        self.worker = threading.Thread(target=self.render_worker, args=(opts,), daemon=True)
        self.worker.start()

    def render_worker(self, opts):
        try:
            info = probe(self.video)
            use_nvenc = getattr(self, "nvenc_ok", None)
            if use_nvenc is None:
                use_nvenc = detect_nvenc()
                self.nvenc_ok = use_nvenc
            rect = crop_rect(info, opts["crop"])
            if opts["fast"] and not rect:
                out = self.render_fast(info, opts)
            else:
                out = self.render_accurate(info, opts, rect, use_nvenc)
            self.post("done_render", out)
        except Cancelled:
            self.post("status", tr("status_render_stopped"))
        except Exception:
            self.post("error", traceback.format_exc(limit=3))

    def _job_dir(self):
        d = os.path.join(JOBS_DIR, time.strftime("%Y%m%d_%H%M%S"))
        os.makedirs(d, exist_ok=True)
        return d

    def render_accurate(self, info, opts, rect, use_nvenc):
        job = self._job_dir()
        fps = info["fps"] if info["fps"] > 0 else 30
        if rect:
            W, H = rect[2], rect[3]
        else:
            W, H = even(info["width"]), even(info["height"])
        crop = opts["crop"] if rect else None
        vf = build_vf(rect, W, H)
        enc = encoder_args(use_nvenc)
        parts = []
        total_dur = sum(s["end"] - s["start"] for s in opts["segments"])
        intro_path = None

        if opts["intro"]:
            self.post("status", tr("status_prep_intro"))
            intro_path = os.path.join(job, "intro.mp4")
            vfi = (f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
                   f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={fps}")
            cmd = [FFMPEG, "-hide_banner", "-nostdin", "-y", "-i", opts["intro"],
                   "-vf", vfi, "-r", f"{fps}"] + enc + [
                   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                   "-ar", "48000", "-ac", "2", "-progress", "pipe:1", "-nostats",
                   "-movflags", "+faststart", intro_path]
            code, err = run_progress(cmd, lambda t: None, lambda: self._cancel)
            if code != 0 or not os.path.isfile(intro_path):
                raise RuntimeError(tr("err_intro2") + err[-800:])
            parts.append(intro_path)
            try:
                d = probe(intro_path)["duration"]
            except Exception:
                d = 0
            total_dur += d

        done = 0.0
        seg_total = sum(s["end"] - s["start"] for s in opts["segments"])

        for i, seg in enumerate(opts["segments"]):
            if self._cancel:
                raise Cancelled()
            seg_path = os.path.join(job, f"seg_{i:03d}.mp4")
            dur = seg["end"] - seg["start"]
            self.post("status", tr("status_cut_seg", i=i + 1, n=len(opts["segments"]),
                                    a=fmt_tc(seg["start"]), b=fmt_tc(seg["end"])))
            cmd = [FFMPEG, "-hide_banner", "-nostdin", "-y",
                   "-ss", f"{seg['start']:.3f}", "-t", f"{dur:.3f}", "-i", self.video]
            if not info["has_audio"]:
                cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            cmd += ["-vf", vf, "-r", f"{fps}"] + enc + [
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-ar", "48000", "-ac", "2"]
            if not info["has_audio"]:
                cmd += ["-map", "0:v:0", "-map", "1:a:0", "-shortest"]
            cmd += ["-progress", "pipe:1", "-nostats", "-movflags", "+faststart", seg_path]

            base = done
            code, err = run_progress(cmd, lambda t: self.post(
                "progress", min(0.97, (base + min(t, dur)) / max(total_dur, 1))),
                lambda: self._cancel)
            if code != 0:
                if use_nvenc:
                    self.post("status", tr("status_nvenc_fallback"))
                    use_nvenc = False
                    enc = encoder_args(False)
                    return self.render_accurate(info, opts, rect, False)
                raise RuntimeError(tr("err_cut") + err[-1200:])
            parts.append(seg_path)
            done += dur

        self.post("status", tr("status_concat"))
        list_path = os.path.join(job, "list.txt")
        with open(list_path, "w", encoding="utf-8") as f:
            f.write(concat_file_lines(parts))
        joined = os.path.join(job, "joined.mp4")
        cmd = [FFMPEG, "-hide_banner", "-nostdin", "-y", "-f", "concat", "-safe", "0",
               "-i", list_path, "-c", "copy", "-movflags", "+faststart", joined]
        res = run(cmd)
        if res.returncode != 0:
            raise RuntimeError(tr("err_concat") + res.stderr.decode("utf-8", "replace")[-1200:])

        self.post("status", tr("status_music"))
        return self.mix_music(joined, opts, total_dur)

    def render_fast(self, info, opts):
        job = self._job_dir()
        parts = []
        if opts["intro"]:
            self.post("status", tr("status_intro_reencode"))
            intro_path = os.path.join(job, "intro.mp4")
            W, H = even(info["width"]), even(info["height"])
            fps = info["fps"] if info["fps"] > 0 else 30
            vfi = (f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
                   f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={fps}")
            enc = encoder_args(getattr(self, "nvenc_ok", False))
            cmd = [FFMPEG, "-hide_banner", "-nostdin", "-y", "-i", opts["intro"],
                   "-vf", vfi] + enc + ["-pix_fmt", "yuv420p", "-c:a", "aac",
                                        "-b:a", "192k", "-ar", "48000", "-ac", "2",
                                        "-movflags", "+faststart", intro_path]
            res = run(cmd)
            if res.returncode != 0:
                raise RuntimeError(tr("err_intro"))
            parts.append(intro_path)

        total_dur = sum(s["end"] - s["start"] for s in opts["segments"])
        done = 0.0
        for i, seg in enumerate(opts["segments"]):
            if self._cancel:
                raise Cancelled()
            seg_path = os.path.join(job, f"seg_{i:03d}.mp4")
            self.post("status", tr("status_cut_fast", i=i + 1, n=len(opts["segments"])))
            cmd = [FFMPEG, "-hide_banner", "-nostdin", "-y", "-ss", f"{seg['start']:.3f}",
                   "-t", f"{seg['end'] - seg['start']:.3f}", "-i", self.video,
                   "-c", "copy", "-avoid_negative_ts", "make_zero", seg_path]
            res = run(cmd)
            if res.returncode != 0:
                raise RuntimeError(tr("err_cut_fast") + res.stderr.decode("utf-8", "replace")[-800:])
            parts.append(seg_path)
            done += seg["end"] - seg["start"]
            self.post("progress", min(0.9, done / max(total_dur, 1)))

        self.post("status", tr("status_concat_short"))
        list_path = os.path.join(job, "list.txt")
        with open(list_path, "w", encoding="utf-8") as f:
            f.write(concat_file_lines(parts))
        joined = os.path.join(job, "joined.mp4")
        cmd = [FFMPEG, "-hide_banner", "-nostdin", "-y", "-f", "concat", "-safe", "0",
               "-i", list_path, "-c", "copy", "-movflags", "+faststart", joined]
        res = run(cmd)
        if res.returncode != 0:
            raise RuntimeError(tr("err_concat") + res.stderr.decode("utf-8", "replace")[-800:])
        self.mix_music(joined, opts, total_dur, info["has_audio"])
        return os.path.basename(opts["out"])

    def mix_music(self, joined, opts, total_dur, has_audio=True):
        music = opts["music"]
        out = opts["out"]
        vol = opts["music_vol"]
        if not music:
            self.post("status", tr("status_saving"))
            if os.path.abspath(joined) != os.path.abspath(out):
                shutil.copyfile(joined, out)
            self.post("progress", 1.0)
            return os.path.basename(out)
        fade_start = max(0.0, total_dur - 3.0)
        if has_audio:
            filt = (f"[1:a]volume={vol:.3f},afade=t=out:st={fade_start:.2f}:d=3[bg];"
                    f"[0:a][bg]amix=inputs=2:duration=first:normalize=0,"
                    f"afade=t=out:st={fade_start:.2f}:d=3[a]")
            maps = ["-map", "0:v", "-map", "[a]"]
        else:
            filt = (f"[1:a]volume={vol:.3f},afade=t=out:st={fade_start:.2f}:d=3[a]")
            maps = ["-map", "0:v", "-map", "[a]"]
        cmd = [FFMPEG, "-hide_banner", "-nostdin", "-y", "-i", joined,
               "-stream_loop", "-1", "-i", music,
               "-filter_complex", filt] + maps + ["-c:v", "copy",
               "-c:a", "aac", "-b:a", "192k", "-shortest",
               "-progress", "pipe:1", "-nostats", "-movflags", "+faststart", out]
        code, err = run_progress(cmd, lambda t: self.post(
            "progress", min(0.99, 0.9 + 0.1 * (t / max(total_dur, 1)))),
            lambda: self._cancel)
        if code != 0:
            raise RuntimeError(tr("err_music") + err[-1200:])
        return os.path.basename(out)

    def load_settings(self):
        global LANG
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8-sig") as f:
                s = json.load(f)
            for key, var in (("target", self.var_target), ("min", self.var_min),
                             ("max", self.var_max), ("music_vol", self.var_music_vol),
                             ("intro", self.var_intro), ("music", self.var_music)):
                if key in s:
                    var.set(str(s[key]))
            code = s.get("lang")
            if code in LANG_CODES:
                self.lang = code
            legacy = {"Без обрезки": "none", "Вручную": "manual",
                      "16:9 — убрать чёрные поля": "169", "9:16 — вертикаль": "916",
                      "1:1 — квадрат": "11"}
            p = s.get("preset", "none")
            self.preset_key = legacy.get(p, p if p in PRESET_KEYS else "none")
        except Exception:
            pass
        LANG = self.lang

    def save_settings(self):
        try:
            s = {
                "target": self.var_target.get(),
                "min": self.var_min.get(),
                "max": self.var_max.get(),
                "music_vol": self.var_music_vol.get(),
                "intro": self.var_intro.get(),
                "music": self.var_music.get(),
                "preset": self.preset_key,
                "lang": self.lang,
            }
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(s, f, ensure_ascii=False, indent=1)
        except Exception:
            pass

    def destroy(self):
        self.save_settings()
        super().destroy()


def selftest(path, out=None, music=None, intro=None, target=25):
    os.makedirs(JOBS_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    print("ffmpeg:", FFMPEG)
    print("ffprobe:", FFPROBE)
    info = probe(path)
    print("info:", info)
    t0 = time.time()
    levels = extract_audio_levels(path, info["duration"], lambda: False, lambda f: None) if info["has_audio"] else []
    print(f"audio levels: {len(levels)} за {time.time() - t0:.1f} с")
    t0 = time.time()
    scenes = extract_scene_events(path, info["duration"], lambda: False, lambda f: None)
    print(f"scene events: {len(scenes)} за {time.time() - t0:.1f} с")
    segs = build_segments(info["duration"], levels, scenes, target * 60, 20, 40,
                          info["has_audio"], True, lambda: False, lambda f: None)
    print(f"segments: {len(segs)}, сумма {sum(s['end'] - s['start'] for s in segs):.1f} с")
    for s in segs[:8]:
        print(f"  {fmt_tc(s['start'])} - {fmt_tc(s['end'])}  score={s['score']:.2f}")
    if out:
        job = os.path.join(JOBS_DIR, "selftest")
        shutil.rmtree(job, ignore_errors=True)
        os.makedirs(job)
        app = App.__new__(App)
        app.q = queue.Queue()
        app._cancel = False
        app.post = lambda k, p=None: None
        app.nvenc_ok = detect_nvenc()
        app.video = path
        opts = {"segments": segs[:3], "crop": {"left": 0, "top": 0, "right": 0, "bottom": 0},
                "intro": intro, "music": music, "music_vol": 0.12, "fast": False, "out": out}
        rect = None
        t0 = time.time()
        App.render_accurate(app, info, opts, rect, app.nvenc_ok)
        print("render:", out, os.path.getsize(out) // 1024, "KB", f"за {time.time() - t0:.1f} с")
        print("result info:", probe(out))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        i = sys.argv.index("--selftest")
        src = sys.argv[i + 1]
        out = None
        music = None
        intro = None
        if "--out" in sys.argv:
            out = sys.argv[sys.argv.index("--out") + 1]
        if "--music" in sys.argv:
            music = sys.argv[sys.argv.index("--music") + 1]
        if "--intro" in sys.argv:
            intro = sys.argv[sys.argv.index("--intro") + 1]
        selftest(src, out, music, intro)
    else:
        app = App()
        app.mainloop()
