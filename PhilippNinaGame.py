import pygame
import sys
import json
import os
import random
import time
from PIL import Image, ImageSequence

pygame.init()

def resource_path(relative_path: str) -> str:
    """
    Liefert einen Pfad zu Ressourcen, der sowohl im Entwicklermodus
    als auch in der von PyInstaller gebauten EXE funktioniert.
    """
    # Wenn als EXE gebündelt (PyInstaller)
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        # Normaler Python-Start: Verzeichnis dieser Datei
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


# region Constants
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700

OBJECT_SIZE = 50

SIDEBAR_WIDTH = 280  # linke Live-Übersicht
PLAYFIELD_WIDTH = WINDOW_WIDTH - SIDEBAR_WIDTH

FPS = 60
FRAME_TIME_CAP = 1.0 / 30.0  # verhindert große DT-Spikes nach Fokuswechseln

FONT_NAME = "arial"
BG_COLOR = (25, 25, 30)
SIDEBAR_BG = (20, 20, 25)
ROOM_BG = (40, 40, 50)
DOOR_COLOR = (200, 200, 200)
TEXT_COLOR = (240, 240, 240)
ICON_READY_COLOR = (0, 200, 0)
ICON_NOT_READY_COLOR = (200, 50, 50)
ICON_BORDER_HIGHLIGHT = (255, 255, 0)

# Opacity der farbigen Flächen (0–255), für Programmierer leicht anpassbar
ACTION_AREA_ALPHA = 200

OBJECT_NEAT_COLOR = (70, 200, 120)
OBJECT_MESSY_COLOR = (220, 90, 90)

ACTION_BAR_BG = (60, 60, 60)
ACTION_BAR_FILL = (0, 200, 200)

NINA_COLOR = (0, 255, 255)
PHILIPP_COLOR = (255, 0, 255)

HEALTH_BAR_BG = (60, 60, 60)
NINA_BAR_COLOR_1 = (255, 120, 150)  # Überanstrengung
NINA_BAR_COLOR_2 = (255, 200, 120)  # Langeweile
PHILIPP_BAR_COLOR_1 = (120, 180, 255)  # Perfektionismus
PHILIPP_BAR_COLOR_2 = (140, 255, 140)  # Hunger

HEAD_SIZE = (80, 80)
PLAYER_SIZE = (28, 40)
NINA_HEAD_FILE = "nina_head.png"
PHILIPP_HEAD_FILE = "philipp_head.png"

# Balancing
DEFAULT_BASE_SPEED = 325  # Pixel pro Sekunde
BASE_SPEED = DEFAULT_BASE_SPEED
SPEED_SLOWDOWN_FACTOR = 0.5
DEFAULT_NINA_ACTION_TIME_NEAT_TO_MESSY = 4.0
NINA_ACTION_TIME_NEAT_TO_MESSY = DEFAULT_NINA_ACTION_TIME_NEAT_TO_MESSY
DEFAULT_PHILIPP_ACTION_TIME_MESSY_TO_NEAT = 3.0
PHILIPP_ACTION_TIME_MESSY_TO_NEAT = DEFAULT_PHILIPP_ACTION_TIME_MESSY_TO_NEAT

# Balken-Maxima
BAR_MAX = 100.0
BAR_INCREASE_PER_ACTION = 20.0  # für Überanstrengung/Perfektionismus
BAR_INCREASE_PER_SEC_NINA_BORED = 2.0
BAR_INCREASE_PER_SEC_PHIL_HUNGRY = 2.0

SCOREBOARD_FILE = "scoreboard.json"
SPEEDUP_ICON_FILE = "speedup.png"
SPEEDUP_ICON_SURFACE = None

# Sonderaktionen Guitar-Hero-Style
SPECIAL_REQUIRED_STREAK = 10
SPECIAL_MIN_INTERVAL = 0.4
SPECIAL_MAX_INTERVAL = 1.1

# Speedup Häufigkeit
SPEEDUP_DURATION = 5.0          # Sekunden doppelter Speed
SPEEDUP_MIN_INTERVAL = 5.0      # Basis-Minimum für Spawn (Sekunden)
SPEEDUP_MAX_INTERVAL = 50.0     # Basis-Maximum für Spawn (Sekunden)
SPEEDUP_FREQUENCY = 1.0         # Faktor für Häufigkeit (1.0 = Standard, >1 = öfter, <1 = seltener)


# Game States
STATE_MENU = "menu"
STATE_INSTRUCTIONS = "instructions"
STATE_SCOREBOARD = "scoreboard"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game_over"
STATE_SETTINGS = "settings"

DIFFICULTY_SETTINGS = {
    "Leichte Unordnung": 0.30,   # 30% der interaktiven Objekte unordentlich
    "Großes Durcheinander": 0.55,
    "Totales Chaos": 0.85,
}

SPEED_PRESET_ORDER = ["Langsam", "Normal", "Schnell"]
SPEED_PRESETS = {
    "Langsam": {
        "BASE_SPEED": int(DEFAULT_BASE_SPEED * 0.75),
        "NINA_ACTION_TIME_NEAT_TO_MESSY": DEFAULT_NINA_ACTION_TIME_NEAT_TO_MESSY * 1.25,
        "PHILIPP_ACTION_TIME_MESSY_TO_NEAT": DEFAULT_PHILIPP_ACTION_TIME_MESSY_TO_NEAT * 1.25,
    },
    "Normal": {
        "BASE_SPEED": DEFAULT_BASE_SPEED,
        "NINA_ACTION_TIME_NEAT_TO_MESSY": DEFAULT_NINA_ACTION_TIME_NEAT_TO_MESSY,
        "PHILIPP_ACTION_TIME_MESSY_TO_NEAT": DEFAULT_PHILIPP_ACTION_TIME_MESSY_TO_NEAT,
    },
    "Schnell": {
        "BASE_SPEED": int(DEFAULT_BASE_SPEED * 1.25),
        "NINA_ACTION_TIME_NEAT_TO_MESSY": DEFAULT_NINA_ACTION_TIME_NEAT_TO_MESSY * 0.6,
        "PHILIPP_ACTION_TIME_MESSY_TO_NEAT": DEFAULT_PHILIPP_ACTION_TIME_MESSY_TO_NEAT * 0.6,
    },
}

OBJECT_SYMBOLS = {
    # Küche
    "Kochfeld": "🍳",
    "Küchenschrank": "🍽",
    "Küchentisch": "🍽",
    "Spülbecken": "🧼",

    # Flur
    "Schuhregal": "👟",
    "Garderobe": "🧥",
    "Ablage": "📦",

    # Arbeitszimmer
    "Schreibtisch": "💻",
    "Regale": "📚",
    "Papierstapel": "📄",

    # Schlafzimmer
    "Bett": "🛏",
    "Schrank": "👗",
    "Klamotten auf Sessel": "🧺",
    "Nachttisch": "📱",

    # Bad
    "Klamotten auf Mülleimer": "🧦",
    "Badschrank": "🧴",
    "Dusche": "🚿",
    "Waschbecken": "🚰",

    # Wohnzimmer
    "Couch": "🛋",
    "Wohnzimmertisch": "☕",
    "Wohnzimmerregale": "📚",
    "TV-Bank": "📺",

    # Sportzimmer
    "Hantelbank": "🏋️",
    "Yoga-Matten": "🧘",
    "Sportregal": "🎒",
    "Boxsack": "🥊",
}


SETTINGS_DEFINITIONS = [
    # name, label, min, max, step, is_int
    ("BASE_SPEED", "Spieler-Geschwindigkeit", 60, 600, 20, True),

    # Basisaktionen
    ("NINA_ACTION_TIME_NEAT_TO_MESSY", "Nina Aktionsdauer (s)", 1.0, 10.0, 0.5, False),
    ("PHILIPP_ACTION_TIME_MESSY_TO_NEAT", "Philipp Aktionsdauer (s)", 1.0, 10.0, 0.5, False),

    # Balken-Dynamik
    ("BAR_INCREASE_PER_ACTION", "Balken + pro Aktion", 0, 100.0, 10, False),
    ("BAR_INCREASE_PER_SEC_NINA_BORED", "Nina Langeweile pro Sek.", 0.5, 10.0, 0.5, False),
    ("BAR_INCREASE_PER_SEC_PHIL_HUNGRY", "Philipp Hunger pro Sek.", 0.5, 10.0, 0.5, False),
    ("BAR_MAX", "Balken-Maximum", 10, 200, 10, True),

    # Sonderaktionen (Pfeilsequenz)
    ("SPECIAL_REQUIRED_STREAK", "Länge Pfeil-Kette", 3, 10, 1, True),

    # Speed-Ups
    ("SPEEDUP_FREQUENCY", "Speed-Up Häufigkeit", 0.5, 5.0, 0.1, False),
    ("SPEEDUP_DURATION", "Speed-Up Dauer (s)", 1.0, 15.0, 0.5, False),

    # Abfucken-Dynamik
    ("ABFUCKEN_DURATION", "Abfucken Dauer (s)", 2.0, 15.0, 0.5, False),
    ("ABFUCKEN_COOLDOWN", "Abfucken Cooldown (s)", 5.0, 120.0, 5.0, False),
    ("ABFUCKEN_DISTANCE_THRESHOLD", "Abfucken Distanz (px)", 40.0, 300.0, 10.0, False),
    ("ABFUCKEN_STUN_DURATION", "Stun-Dauer Verlierer (s)", 2.0, 20.0, 1.0, False),

    # Visuals / Lesbarkeit
    ("ACTION_AREA_ALPHA", "Objekt-Opacity (0–255)", 50, 255, 5, True),
]

ASSET_DIR = resource_path("assets")
ICON_SUBDIR = "icons"
ROOM_BG_SUBDIR = "rooms"

OBJECT_ICON_FILES = {
    "Kochfeld": "kochfeld.png",
    "Küchenschrank": "kuechenschrank.png",
    "Küchentisch": "kuechentisch.png",
    "Spülbecken": "spuelbecken.png",

    "Schuhregal": "schuhregal.png",
    "Garderobe": "garderobe.png",
    "Ablage": "ablage.png",

    "Schreibtisch": "schreibtisch.png",
    "Regale": "regale.png",
    "Papierstapel": "papierstapel.png",

    "Bett": "bett.png",
    "Schrank": "schrank.png",
    "Klamotten auf Sessel": "klamotten_sessel.png",
    "Nachttisch": "nachttisch.png",

    "Klamotten auf Mülleimer": "klamotten_muelleimer.png",
    "Badschrank": "badschrank.png",
    "Dusche": "dusche.png",
    "Waschbecken": "waschbecken.png",

    "Couch": "couch.png",
    "Wohnzimmertisch": "wohnzimmertisch.png",
    "Wohnzimmerregale": "wohnzimmerregale.png",
    "TV-Bank": "tvbank.png",

    "Hantelbank": "hantelbank.png",
    "Yoga-Matten": "yogamatten.png",
    "Sportregal": "sportregal.png",
    "Boxsack": "boxsack.png",
}

ROOM_BACKGROUND_FILES = {
    "Küche": "kueche_bg.png",
    "Flur": "flur_bg.png",
    "Arbeitszimmer": "arbeitszimmer_bg.png",
    "Sportzimmer": "sportzimmer_bg.png",
    "Schlafzimmer": "schlafzimmer_bg.png",
    "Wohnzimmer": "wohnzimmer_bg.png",
    "Bad": "bad_bg.png",
}

SPECIAL_ICON_SUBDIR = "special_icons"
SPECIAL_ICON_FILES = {
    # Dateinamen kannst du frei anpassen
    "chillen": "special_chillen.png",
    "instagram": "special_instagram.png",
    "programmieren": "special_programmieren.png",
    "essen": "special_essen.png",
    "abfucken": "special_abfucken.png",  # NEU
}

SPECIAL_ICON_SURFACES = {}

SPECIAL_VIDEO_SUBDIR = "special_videos"

SPECIAL_VIDEO_GIF_FILES = {
    "chillen": "chillen.gif",
    "instagram": "instagram.gif",
    "programmieren": "programmieren.gif",
    "essen": "essen.gif",
    "abfucken": "abfucken.gif",  # NEU
}

# Zerlegte GIFs: Frames + Dauer pro Frame (Sekunden)
SPECIAL_VIDEO_FRAMES = {}
SPECIAL_VIDEO_DURATIONS = {}
DEFAULT_GIF_FRAME_DURATION = 0.08  # Fallback: 80 ms pro Frame


AUDIO_SUBDIR = "audio"
MAIN_MUSIC_FILE = "game_loop.ogg"
ABFUCKEN_LOOP_FILE = "abfucken_loop.ogg"
SFX_FILES = {
    "special_chillen": "sfx_chillen.wav",
    "special_instagram": "sfx_instagram.wav",
    "special_programmieren": "sfx_programmieren.wav",
    "special_essen": "sfx_essen.wav",
    "nina_mess": "sfx_nina_unordnung.wav",
    "philipp_clean": "sfx_philipp_aufraeumen.wav",
    "speedup": "sfx_speedup.wav",
    "game_over": "sfx_game_over.wav",
    "abfucken_loop": ABFUCKEN_LOOP_FILE,
}


OBJECT_ICON_SURFACES = {}
ROOM_BACKGROUND_SURFACES = {}

ABFUCKEN_DURATION = 5.0          # Dauer des Abfucken-Duells in Sekunden
ABFUCKEN_COOLDOWN = 25.0         # Cooldown zwischen zwei Abfucken-Sessions
ABFUCKEN_DISTANCE_THRESHOLD = 120  # max. Abstand zwischen Spielern, um Abfucken starten zu können
ABFUCKEN_STUN_DURATION = 10.0    # Dauer der Bewegungssperre für den Verlierer

INSTRUCTION_LINE_HEIGHT = 26
INSTRUCTIONS_START_Y = 110
INSTRUCTIONS_BOTTOM_MARGIN = 60
INSTRUCTION_BODY_SPACING = 6
INSTRUCTION_H1_SPACING_BEFORE = 35
INSTRUCTION_H1_SPACING_AFTER = 8
INSTRUCTION_H2_SPACING_BEFORE = 10
INSTRUCTION_H2_SPACING_AFTER = 4
INSTRUCTION_LINES = [
    # (Text, Stil) – Stil: "h1", "h2", "body", "bullet"

    ("Überblick", "h1"),
    ("„Alltag von Philipp & Nina“ ist ein kooperativ-kompetitives Couch-Co-Op-Spiel in einer gemeinsamen Wohnung.",
     "body"),
    ("Nina sorgt für Chaos, Philipp versucht aufzuräumen. Räume, Gegenstände und Sonderaktionen bilden typische Alltagssituationen nach – mit Humor.",
     "body"),

    ("Ziel des Spiels", "h1"),
    ("Das Spiel endet, wenn alle interaktiven Gegenstände ordentlich sind.", "bullet"),
    ("Nina „gewinnt“, wenn sie das Chaos möglichst lange aufrechterhält.", "bullet"),
    ("Philipp „gewinnt“ immer, weil am Ende alles aufgeräumt ist – je länger das dauert, desto erfolgreicher war Nina.",
     "bullet"),

    ("Steuerung", "h1"),
    ("Nina", "h2"),
    ("Bewegung: W (hoch), A (links), S (runter), D (rechts)", "bullet"),
    ("Aktion: Leertaste", "bullet"),
    ("Philipp", "h2"),
    ("Bewegung: Pfeiltasten", "bullet"),
    ("Aktion: Enter", "bullet"),

    ("Wohnung & Gegenstände", "h1"),
    ("Die Wohnung besteht aus Küche, Flur, Wohnzimmer, Schlafzimmer, Arbeitszimmer, Sportzimmer und Bad.",
     "body"),
    ("Räume sind nur über Türen vom Flur aus betretbar.", "bullet"),
    ("Interaktive Gegenstände sind durch farbige Flächen und Status-Icons markiert:", "body"),
    ("Grün: ordentlich · Rot: unordentlich", "bullet"),
    ("Die Transparenz dieser Flächen kann im Settings-Menü angepasst werden.", "bullet"),

    ("Interaktionen mit Gegenständen", "h1"),
    ("Nina kann nur ordentliche Gegenstände unordentlich machen.", "bullet"),
    ("Philipp kann nur unordentliche Gegenstände aufräumen.", "bullet"),
    ("Steht eine Figur nah genug an einem passenden Gegenstand, leuchtet das Icon über dem Objekt.", "bullet"),
    ("Halte dann die Aktionstaste gedrückt, um die Aktion auszuführen.", "bullet"),
    ("Über der Figur erscheint ein Fortschrittsbalken, der die verbleibende Aktionszeit zeigt.", "bullet"),

    ("Statusbalken der Spieler", "h1"),
    ("Nina – Überanstrengung", "h2"),
    ("Steigt mit jeder Unordnungs-Aktion. Ist der Balken voll, bewegt sich Nina nur noch sehr langsam, bis sie im Wohnzimmer auf der Couch „Chillen“ als Sonderaktion ausführt.",
     "body"),
    ("Nina – Langeweile", "h2"),
    ("Steigt automatisch mit der Zeit. Ist der Balken voll, dauern ihre Unordnungs-Aktionen doppelt so lange, bis sie im Schlafzimmer am Bett „Instagram“ als Sonderaktion macht.",
     "body"),
    ("Philipp – Perfektionismus", "h2"),
    ("Steigt mit jeder Aufräum-Aktion. Ist der Balken voll, dauern seine Aufräum-Aktionen doppelt so lange, bis er im Arbeitszimmer am Schreibtisch „Programmieren“ als Sonderaktion ausführt.",
     "body"),
    ("Philipp – Hunger", "h2"),
    ("Steigt automatisch mit der Zeit. Ist der Balken voll, bewegt sich Philipp nur noch sehr langsam, bis er in der Küche am Kochfeld „Essen“ als Sonderaktion macht.",
     "body"),

    ("Sonderaktionen (Chillen, Instagram, Programmieren, Essen)", "h1"),
    ("Wird einer der oben genannten Balken voll, erscheint an einem bestimmten Objekt ein Icon für die passende Sonderaktion.",
     "bullet"),
    ("Nur der jeweilige Spieler kann diese Aktion auslösen (z.B. Nina an der Couch für „Chillen“).", "bullet"),
    ("Nach dem Start der Sonderaktion erscheint eine Pfeil-Sequenz (↑ → ↓ ←) auf dem Bildschirm.", "body"),
    ("Nina gibt die Sequenz mit WASD ein, Philipp mit den Pfeiltasten.", "bullet"),
    ("Jeder richtige Schritt färbt den entsprechenden Pfeil grün, Fehler setzen die Sequenz zurück.", "bullet"),
    ("Bei vollständig korrekter Eingabe wird der zugehörige Statusbalken geleert, ein spielerspezifischer Spruch angezeigt und ein animiertes GIF über der Figur abgespielt.",
     "bullet"),

    ("Speed-Ups", "h1"),
    ("In zufälligen Zeitabständen erscheinen Speed-Up-Symbole auf der Map.", "bullet"),
    ("Die Häufigkeit und Dauer der Speed-Ups können im Settings-Menü angepasst werden.", "bullet"),
    ("Läuft ein Spieler darüber, erhält er für einige Sekunden doppelte Bewegungsgeschwindigkeit.", "bullet"),
    ("Ein gelber Balken über der Figur zeigt die verbleibende Speed-Up-Zeit an.", "bullet"),

    ("Abfucken – Duo-Spezialaktion", "h1"),
    ("Sind Nina und Philipp nah genug beieinander und der Abfucken-Cooldown ist abgelaufen, erscheint ein Abfucken-Icon über ihren Köpfen.",
     "body"),
    ("Drückt einer der beiden seine Aktionstaste, startet „Abfucken“:", "body"),
    ("Beide Spieler können sich währenddessen nicht bewegen, alle anderen Aktionen werden abgebrochen.",
     "bullet"),
    ("Über den Köpfen der Spieler zählen Anzeigen, wie oft ihre Aktionstaste gedrückt wurde.", "bullet"),
    ("Zwischen den Figuren läuft ein spezielles Abfucken-GIF.", "bullet"),
    ("Nach Ablauf des Abfucken-Timers gewinnt der Spieler mit den meisten Hits:", "body"),
    ("Der Gewinner ruft einen zufälligen Gewinnerspruch.", "bullet"),
    ("Der Verlierer ruft einen Verliererspruch und ist für einige Sekunden gestunnt (roter Balken über der Figur).",
     "bullet"),
    ("Während des Cooldowns kann kein neues Abfucken gestartet werden. Eine zentrale Leiste oben zeigt Dauer, Cooldown oder „bereit“ (voll, gelb blinkend).",
     "body"),

    ("Scoreboard & Spielende", "h1"),
    ("Sind alle Gegenstände ordentlich, endet das Spiel.", "bullet"),
    ("Eine Abschlussübersicht zeigt u.a. Spielzeit, von Nina unordentlich gemachte und von Philipp aufgeräumte Gegenstände.",
     "bullet"),
    ("Diese Daten werden im Scoreboard gespeichert und können später eingesehen werden.", "bullet"),

    ("Game-Settings", "h1"),
    ("Im Hauptmenü gibt es einen Button „Game-Settings“.", "body"),
    ("Dort können u.a. folgende Parameter angepasst werden:", "body"),
    ("Bewegungsgeschwindigkeit der Spieler", "bullet"),
    ("Dauer der Aufräum-/Unordnungs-Aktionen", "bullet"),
    ("Anstiegsgeschwindigkeit der Statusbalken und deren Maximum", "bullet"),
    ("Länge der Pfeil-Sequenzen für Sonderaktionen", "bullet"),
    ("Häufigkeit und Dauer der Speed-Ups", "bullet"),
    ("Abfucken-Dauer, Cooldown, Distanz-Schwelle und Stun-Dauer", "bullet"),
    ("Transparenz der farbigen Interaktionsflächen", "bullet"),
    ("Einstellungen gelten für neue Runden ab dem nächsten Spielstart.", "body"),

    ("Bedienung & Navigation", "h1"),
    ("ESC im laufenden Spiel: zurück ins Hauptmenü.", "bullet"),
    ("Scoreboard, Anleitung und Settings: ESC / Backspace / Enter führen zurück ins Hauptmenü.", "bullet"),
    ("Viel Spaß beim gemeinsamen Chaos, Aufräumen und Abfucken!", "body"),
]
# endregion

# region Helpers
def create_oval_masked_head(image, size):
    """
    Nimmt ein beliebiges Bild (Surface) und liefert ein auf 'size'
    skaliertes, OVAL ausgeschnittenes Kopf-Bild (Surface mit Alpha).
    """
    w, h = size

    # Bild passend skalieren (Seitenverhältnis beibehalten)
    iw, ih = image.get_size()
    scale = min(w / iw, h / ih)
    new_size = (max(1, int(iw * scale)), max(1, int(ih * scale)))
    scaled = pygame.transform.smoothscale(image, new_size)

    # Ziel-Surface mit Transparenz
    temp = pygame.Surface((w, h), pygame.SRCALPHA)

    # Skaliertes Bild zentriert auf das Ziel-Surface blitten
    scaled_rect = scaled.get_rect(center=(w // 2, h // 2))
    temp.blit(scaled, scaled_rect.topleft)

    # Elliptische Maske in gleicher Größe erzeugen
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(mask, (255, 255, 255, 255), mask.get_rect())

    # Maske anwenden: alles außerhalb der Ellipse wird transparent
    temp.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    return temp


def load_gif_frames(path):
    """Lädt ein GIF und gibt (frames, durations) zurück.

    frames: Liste von pygame.Surface
    durations: Liste von Sekunden pro Frame
    """
    frames = []
    durations = []

    try:
        pil_img = Image.open(path)
    except Exception as e:
        print(f"[ERROR] GIF konnte nicht geöffnet werden: {path} ({e})")
        return frames, durations

    is_animated = getattr(pil_img, "is_animated", False)
    if is_animated:
        # Alle Frames durchgehen
        for frame in ImageSequence.Iterator(pil_img):
            frame_rgba = frame.convert("RGBA")
            mode = frame_rgba.mode
            size = frame_rgba.size
            data = frame_rgba.tobytes()
            surf = pygame.image.fromstring(data, size, mode).convert_alpha()
            frames.append(surf)

            # Dauer pro Frame in ms (GIF-Metadaten) -> Sekunden
            dur_ms = frame.info.get("duration", int(DEFAULT_GIF_FRAME_DURATION * 1000))
            dur = max(0.01, dur_ms / 1000.0)  # nie 0
            durations.append(dur)
    else:
        # Nicht-animiertes Bild als „1-Frame-GIF“
        frame_rgba = pil_img.convert("RGBA")
        mode = frame_rgba.mode
        size = frame_rgba.size
        data = frame_rgba.tobytes()
        surf = pygame.image.fromstring(data, size, mode).convert_alpha()
        frames.append(surf)
        durations.append(DEFAULT_GIF_FRAME_DURATION)

    return frames, durations


def load_scoreboard():
    if not os.path.exists(SCOREBOARD_FILE):
        return []
    try:
        with open(SCOREBOARD_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_scoreboard(scores):
    try:
        with open(SCOREBOARD_FILE, "w", encoding="utf-8") as f:
            json.dump(scores, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def draw_text(surface, text, size, color, x, y, align="topleft", bold=False):
    font = pygame.font.SysFont(FONT_NAME, size, bold=bold)
    txt_surf = font.render(text, True, color)
    rect = txt_surf.get_rect()
    setattr(rect, align, (x, y))
    surface.blit(txt_surf, rect)
# endregion


class SpeedUpPickup:
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)

    def draw(self, surface):
        center = self.rect.center
        radius = min(self.rect.width, self.rect.height) // 2

        # Gelber Kreis als Hintergrund für bessere Sichtbarkeit
        pygame.draw.circle(surface, (255, 215, 0), center, radius)
        pygame.draw.circle(surface, (255, 255, 255), center, radius, 2)

        if SPEEDUP_ICON_SURFACE is not None:
            max_w = self.rect.width - 6
            max_h = self.rect.height - 6
            iw, ih = SPEEDUP_ICON_SURFACE.get_size()
            scale = min(max_w / iw, max_h / ih, 1.0)
            new_size = (int(iw * scale), int(ih * scale))
            icon_scaled = pygame.transform.smoothscale(SPEEDUP_ICON_SURFACE, new_size)
            icon_rect = icon_scaled.get_rect(center=center)
            surface.blit(icon_scaled, icon_rect)
        else:
            # Fallback: Blitz-Symbol, falls kein Bild vorhanden
            font = pygame.font.SysFont(FONT_NAME, 20, bold=True)
            txt_surf = font.render("⚡", True, (0, 0, 0))
            txt_rect = txt_surf.get_rect(center=center)
            surface.blit(txt_surf, txt_rect)


class InteractiveObject:
    def __init__(self, room, name, rect, initial_neat=True):
        self.room = room
        self.name = name
        self.rect = pygame.Rect(rect)
        self.is_neat = initial_neat
        self.icon_radius = 10
        # Icon-Position oben mittig auf Objekt
        self.icon_pos = (self.rect.centerx, self.rect.top - 12)
        # Für Zustandswechsel andere Darstellung
        self.detail_offset = random.randint(-3, 3)
        # Symbol (Icon) auf dem Objekt
        self.symbol = OBJECT_SYMBOLS.get(name, "?")

    def draw(self, surface):
        # Objektkörper mit einstellbarer Opacity
        color = OBJECT_NEAT_COLOR if self.is_neat else OBJECT_MESSY_COLOR

        # Alpha-Surface für die farbige Fläche
        tmp = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.rect(
            tmp,
            (color[0], color[1], color[2], ACTION_AREA_ALPHA),
            tmp.get_rect(),
            border_radius=5,
        )
        surface.blit(tmp, self.rect.topleft)

        # Rahmen ohne Alpha (damit er klar bleibt)
        inner = self.rect.inflate(-4, -4)
        pygame.draw.rect(
            surface,
            (color[0] - 20, color[1] - 20, color[2] - 20),
            inner,
            2,
            border_radius=5,
        )

        # Optional: Icon-Bild zentriert im Rechteck
        icon_surf = OBJECT_ICON_SURFACES.get(self.name)
        if icon_surf is not None:
            max_w = self.rect.width - 8
            max_h = self.rect.height - 8
            iw, ih = icon_surf.get_size()
            scale = min(max_w / iw, max_h / ih, 1.5)
            new_size = (int(iw * scale), int(ih * scale))
            icon_scaled = pygame.transform.smoothscale(icon_surf, new_size)
            icon_rect = icon_scaled.get_rect(center=self.rect.center)
            surface.blit(icon_scaled, icon_rect)

        # Zustandssymbol (rot/grün) über dem Objekt, ebenfalls mit Opacity
        color_icon = (0, 220, 0) if self.is_neat else (220, 40, 40)
        radius = self.icon_radius
        icon_size = radius * 2 + 4
        icon_surf = pygame.Surface((icon_size, icon_size), pygame.SRCALPHA)
        pygame.draw.circle(
            icon_surf,
            (color_icon[0], color_icon[1], color_icon[2], ACTION_AREA_ALPHA),
            (icon_size // 2, icon_size // 2),
            radius,
        )
        surface.blit(
            icon_surf,
            (self.icon_pos[0] - icon_size // 2, self.icon_pos[1] - icon_size // 2),
        )

    def draw_icon_highlight(self, surface):
        # Leuchtender Rand
        pygame.draw.circle(surface, ICON_BORDER_HIGHLIGHT, self.icon_pos, self.icon_radius + 4, 2)


class SpecialActionPattern:
    """
    Sonderaktions-Mini-Spiel:
    Eine feste Sequenz aus Pfeilen (up/right/down/left), die in der richtigen
    Reihenfolge eingegeben werden muss.
    - sequence: Liste von Strings wie 'up', 'down', ...
    - current_index: Wie viele Pfeile bereits korrekt eingegeben wurden.
    """
    def __init__(self, length=None):
        if length is None:
            length = SPECIAL_REQUIRED_STREAK
        self.sequence = self.generate_sequence(length)
        self.current_index = 0
        self.active = True
        self.finished_successfully = False

    def generate_sequence(self, length):
        dirs = ["up", "right", "down", "left"]
        return [random.choice(dirs) for _ in range(length)]

    def reset(self):
        self.current_index = 0

    def handle_input(self, direction):
        """
        direction: 'up', 'down', 'left', 'right' (oder None)
        Rückgabe True, wenn die komplette Sequenz erfolgreich abgeschlossen wurde.
        """
        if not self.active or self.finished_successfully or direction is None:
            return False

        expected = self.sequence[self.current_index]
        if direction == expected:
            self.current_index += 1
            if self.current_index >= len(self.sequence):
                self.finished_successfully = True
                self.active = False
                return True
        else:
            # Fehler -> wieder von vorne
            self.reset()
        return False

    def draw(self, surface, center_x, y):
        if not self.active:
            return

        box_size = 32
        spacing = 8
        total_width = len(self.sequence) * box_size + (len(self.sequence) - 1) * spacing
        x_start = center_x - total_width // 2

        for i, direction in enumerate(self.sequence):
            rect = pygame.Rect(x_start + i * (box_size + spacing), y, box_size, box_size)

            if i < self.current_index:
                bg = (0, 180, 0)      # schon korrekt
            elif i == self.current_index:
                bg = (80, 80, 120)    # aktueller Schritt
            else:
                bg = (50, 50, 60)

            pygame.draw.rect(surface, bg, rect, border_radius=6)
            pygame.draw.rect(surface, (230, 230, 230), rect, 2, border_radius=6)

            arrow_char = {"up": "↑", "down": "↓", "left": "←", "right": "→"}[direction]
            draw_text(surface, arrow_char, 22, (255, 255, 255), rect.centerx, rect.centery, "center")


class Player:
    def __init__(self, name, x, y, color, key_scheme, is_nina=True,
                 base_speed=BASE_SPEED, action_duration_factor=1.0):
        self.name = name
        self.rect = pygame.Rect(0, 0, PLAYER_SIZE[0], PLAYER_SIZE[1])
        self.rect.center = (x, y)
        self.color = color
        self.is_nina = is_nina

        self.key_scheme = key_scheme
        self.speed = base_speed
        self.action_duration_factor = action_duration_factor
        self._residual_move_x = 0.0
        self._residual_move_y = 0.0
        self.movement_bounds = None

        # Bild für den Kopf (wird von außen gesetzt)
        self.head_image = None

        # Kopf-Bereich für späteres Bild
        self.head_rect = pygame.Rect(0, 0, HEAD_SIZE[0], HEAD_SIZE[1])

        # Aktionszustände
        self.current_action_obj = None
        self.current_action_time = 0.0
        self.current_action_duration = 0.0

        # Sprechblasen
        self.current_phrase = ""
        self.phrase_timer = 0.0
        if self.is_nina:
            self.phrases = [
                "Mal sehen, was ich anstellen kann...",
                "Ups, das war nicht geplant!",
                "Da war wieder der Aufräumerich am Werk!",
                "Ein paar Krümel hier, ein bisschen Staub da...",
                "Hier stell ich jetzt erstmal meinen Rucksack ab",
                "Ein super Ort für meine Wäsche, oder?",
                "Dem Aufräumerich zeig ich's!",
                "Mensch, Philipp ist echt pingelig...",
            ]
        else:
            self.phrases = [
                "Das findet Nina bestimmt nicht wieder... Egal.",
                "Da liegt ja schon wieder was rum....",
                "Schön sauber und ordentlich!",
                "Alles muss gewienert sein!",
                "Hier sieht's aus wie bei Hempels unterm Sofa!",
                "Wenn ich die Sachen nicht wegräume, tut's ja keiner...",
            ]

        # Balken
        if self.is_nina:
            self.bar1_name = "Überanstrengung"
            self.bar2_name = "Langeweile"
        else:
            self.bar1_name = "Perfektionismus"
            self.bar2_name = "Hunger"

        self.bar1_value = 0.0
        self.bar2_value = 0.0

        # Merken, ob der Vollzustand schon angesagt wurde
        self.bar1_full_announced = False
        self.bar2_full_announced = False

        # Feste Sätze, wenn ein Balken voll wird
        if self.is_nina:
            self.bar1_full_sentence = "5 Minuten Couch-Chillen, ok?"
            self.bar2_full_sentence = "Reicht jetzt heute, jetzt erstmal Instagram"
        else:
            self.bar1_full_sentence = "So, ich gehe jetzt programmieren"
            self.bar2_full_sentence = "Ich hab so Hunger!"

        self.bar1_value = 0.0
        self.bar2_value = 0.0

        # Special Action
        self.special_active = False
        self.special_pattern = None
        self.special_type = None  # "chillen", "instagram", "programmieren", "essen"

        # Zähler für Score
        self.objects_changed_count = 0

        # Speed-Up Status
        self.speed_boost_remaining = 0.0
        self.speed_boost_total = 0.0

        # Abfucken-Animation (wird global über Game gesteuert, aber Player hält Zähler)
        self.abfucken_win_phrases = [
            "Na, haben wir keine Kraft mehr?",
            "Endlich mal lange wach bleiben.",
            "Jetzt hat der Aufräumerich mal Sendepause!",
        ] if self.is_nina else [
            "Komm, aufstehen jetzt du Fisch",
            "Endlich in Ruhe Podcast hören",
            "So, heute geht's mal früh ins Bett",
            "Meeeeeee-Time!"
        ]

        self.abfucken_lose_phrases = [
            "Na, hamm wa Spass?",
            "Spielstopp!",
            "Ock",
            "Stopp, stopp, stopp, stopp, stopp, das kitzelt!",
            "Hamm wa langeweile?"
        ] if self.is_nina else [
            "Ock",
            "Na, sind wir wieder ein Gecko heute",
            "Dann geh doch zu Netto!",
            "Deinen Kaffee kannst du dir selbst machen",
            "Morgen früh stell ich um 5:30 Uhr den Wecker"
        ]

        # Stun nach verlorenen Abfucken
        self.stun_remaining = 0.0


        # Spezielle Sätze pro Sonderaktion
        self.special_phrases = {
            "chillen": [
                "ZzZzZz...",
                "Das war gut!",
                "Sind 5 Minuten schon vorbei!?",
            ],
            "instagram": [
                "Das muss ich gleich Philipp zeigen...",
                "Oh, Berge :D",
                "Oh, schon wieder 2 Stunden vorbei",
                "Tolles Rezept, das muss ich mir merekn",
            ],
            "programmieren": [
                "Kann jetzt nicht, muss mich konzentrieren.",
                "Da frage ich mal ChatGPT.",
                "Debugging ist wie Detektivarbeit.",
                "Ich liebe sauberen Code.",
            ],
            "essen": [
                "Jetzt erstmal auf den Boden legen",
                "Boah, unnormal ey",
                "Und jetzt Kaki",
                "",
            ],
        }

        # Sonderaktion-Ziel (Objekt, über dem Video/Icon gezeigt werden kann)
        self.special_target_object = None

        self.special_video_time = 0.0
        self.special_video_frame_index = 0

    def start_special_action(self, special_type, target_object=None):
        self.special_active = True
        self.special_type = special_type
        self.special_pattern = SpecialActionPattern()
        self.special_target_object = target_object

        # GIF-Animation zurücksetzen
        self.special_video_time = 0.0
        self.special_video_frame_index = 0

    def cancel_special_action(self):
        self.special_active = False
        self.special_type = None
        self.special_pattern = None
        self.special_target_object = None
        self.special_video_time = 0.0
        self.special_video_frame_index = 0

    def update_special_action(self, dt, is_action_pressed):
        if not self.special_active or self.special_pattern is None:
            return False
        self.special_pattern.update(dt, is_action_pressed)
        if self.special_pattern.finished_successfully:
            # Erfolg
            self.special_active = False
            return True
        return False

    def trigger_phrase(self):
        if not self.phrases:
            return
        self.current_phrase = random.choice(self.phrases)
        self.phrase_timer = 2.5

    def trigger_special_phrase(self, special_type):
        phrases = self.special_phrases.get(special_type)
        if not phrases:
            return
        self.current_phrase = random.choice(phrases)
        self.phrase_timer = 2.5

    def update(self, dt, keys, walls):
        # Kopfposition updaten
        self.head_rect.midbottom = (self.rect.centerx, self.rect.top - 10)

        # Sprechblasen
        if self.phrase_timer > 0:
            self.phrase_timer -= dt
            if self.phrase_timer < 0:
                self.phrase_timer = 0
                self.current_phrase = ""

        # Speed-Up Timer
        self.update_speed_boost(dt)

        # Stun nach verlorenem Abfucken: keine Bewegung
        if self.stun_remaining > 0:
            self.stun_remaining -= dt
            if self.stun_remaining < 0:
                self.stun_remaining = 0.0
            # keine Bewegung möglich, aber Sprechblasen/GIFs etc. laufen weiter
            return

        if self.special_active:
            # während Sonderaktion keine Bewegung
            return

        vx = vy = 0
        if keys[self.key_scheme["up"]]:
            vy -= 1
        if keys[self.key_scheme["down"]]:
            vy += 1
        if keys[self.key_scheme["left"]]:
            vx -= 1
        if keys[self.key_scheme["right"]]:
            vx += 1

        # Normalisieren für diagonale Bewegung
        length = (vx ** 2 + vy ** 2) ** 0.5
        if length > 0:
            vx /= length
            vy /= length

        # Speed modifiers
        current_speed = self.speed

        # Speed-Up aktiv?
        if self.speed_boost_remaining > 0:
            current_speed *= 2.0

        # Malus durch volle Balken
        if self.is_nina and self.bar1_value >= BAR_MAX:
            # Überanstrengung -> 20% Speed
            current_speed *= SPEED_SLOWDOWN_FACTOR
        if (not self.is_nina) and self.bar2_value >= BAR_MAX:
            # Hunger -> 20% Speed
            current_speed *= SPEED_SLOWDOWN_FACTOR

        dx = vx * current_speed * dt
        dy = vy * current_speed * dt
        self._apply_movement_with_collision(dx, dy, walls)
    def _apply_movement_with_collision(self, dx, dy, walls):
        """Nutze Restwerte für weiche Bewegung und korrigiere nach Achse für stabile Kollisionen."""
        total_dx = dx + self._residual_move_x
        move_x = int(total_dx)
        self._residual_move_x = total_dx - move_x
        self._move_axis(move_x, walls, axis="x")

        total_dy = dy + self._residual_move_y
        move_y = int(total_dy)
        self._residual_move_y = total_dy - move_y
        self._move_axis(move_y, walls, axis="y")

        if self.movement_bounds is not None:
            self.rect.clamp_ip(self.movement_bounds)

    def _move_axis(self, amount, walls, axis="x"):
        """Bewege die Figur in kleinen Schritten, um Durchtunneln zu vermeiden."""
        if amount == 0:
            return

        max_step = 6
        while amount != 0:
            step = max(-max_step, min(max_step, amount))
            if axis == "x":
                self.rect.x += step
            else:
                self.rect.y += step

            collided = False
            for wall in walls:
                if self.rect.colliderect(wall):
                    collided = True
                    if axis == "x":
                        if step > 0:
                            self.rect.right = wall.left
                        else:
                            self.rect.left = wall.right
                    else:
                        if step > 0:
                            self.rect.bottom = wall.top
                        else:
                            self.rect.top = wall.bottom
                    amount = 0
                    break

            if collided:
                break

            amount -= step

    def set_movement_bounds(self, bounds_rect):
        if bounds_rect:
            self.movement_bounds = bounds_rect.copy()
            self.rect.clamp_ip(self.movement_bounds)
        else:
            self.movement_bounds = None


    def draw(self, surface):
        # Körper
        pygame.draw.rect(surface, self.color, self.rect, border_radius=8)

        # Kopf (Bild, falls vorhanden, sonst Platzhalter), Bild ist bereits oval maskiert
        if self.head_image is not None:
            # Kopfbild ist bereits auf HEAD_SIZE skaliert und oval ausgeschnitten
            surface.blit(self.head_image, self.head_rect.topleft)
        else:
            # grauer Platzhalter-Kopf
            pygame.draw.ellipse(surface, (230, 230, 230), self.head_rect)
            pygame.draw.ellipse(surface, (150, 150, 150), self.head_rect, 2)

        # Ovale Kontur um den Kopf (auch für Bild)
        pygame.draw.ellipse(surface, (50, 50, 50), self.head_rect, 2)


        # Name
        draw_text(surface, self.name, 14, TEXT_COLOR, self.rect.centerx, self.rect.bottom + 2, "midtop")

        # Sprechblase
        if self.current_phrase:
            font = pygame.font.SysFont(FONT_NAME, 16)
            phrase_surf = font.render(self.current_phrase, True, TEXT_COLOR)
            pad = 6
            bubble_rect = phrase_surf.get_rect()
            bubble_rect.midbottom = (self.rect.centerx, self.rect.top - 6)
            bubble_rect.inflate_ip(pad * 2, pad * 2)
            pygame.draw.rect(surface, (0, 0, 0, 128), bubble_rect, border_radius=6)
            pygame.draw.rect(surface, (200, 200, 200), bubble_rect, 1, border_radius=6)
            surface.blit(phrase_surf, phrase_surf.get_rect(center=bubble_rect.center))

    def start_object_action(self, obj):
        self.current_action_obj = obj
        self.current_action_time = 0.0

        # Basisdauer
        if self.is_nina:
            base = NINA_ACTION_TIME_NEAT_TO_MESSY * self.action_duration_factor
            # Verdoppeln, wenn Langeweile voll
            if self.bar2_value >= BAR_MAX:
                base *= 2.0
        else:
            base = PHILIPP_ACTION_TIME_MESSY_TO_NEAT * self.action_duration_factor
            # Verdoppeln, wenn Perfektionismus voll
            if self.bar1_value >= BAR_MAX:
                base *= 2.0
        self.current_action_duration = base

    def cancel_object_action(self):
        self.current_action_obj = None
        self.current_action_time = 0.0
        self.current_action_duration = 0.0

    def update_object_action(self, dt):
        if not self.current_action_obj:
            return False
        self.current_action_time += dt
        if self.current_action_time >= self.current_action_duration:
            # Aktion abgeschlossen
            self.current_action_obj.is_neat = not self.current_action_obj.is_neat
            self.objects_changed_count += 1

            # Balken erhöhen (Überanstrengung/Perfektionismus)
            prev_bar1 = self.bar1_value
            self.bar1_value = min(BAR_MAX, self.bar1_value + BAR_INCREASE_PER_ACTION)
            if prev_bar1 < BAR_MAX <= self.bar1_value:
                self.on_bar_full(1)

            self.trigger_phrase()
            self.cancel_object_action()
            return True

        return False

    def draw_action_bar(self, surface):
        if self.current_action_obj is None or self.current_action_duration <= 0:
            return
        ratio = self.current_action_time / self.current_action_duration
        ratio = max(0.0, min(1.0, ratio))

        w = 120
        h = 10
        rect = pygame.Rect(0, 0, w, h)
        rect.midbottom = (self.rect.centerx, self.rect.top - 4)

        pygame.draw.rect(surface, ACTION_BAR_BG, rect, border_radius=4)
        inner = rect.inflate(-2, -2)
        fill_width = int(inner.width * ratio)
        fill_rect = pygame.Rect(inner.left, inner.top, fill_width, inner.height)
        pygame.draw.rect(surface, ACTION_BAR_FILL, fill_rect, border_radius=4)

    def draw_speed_boost_bar(self, surface):
        if self.speed_boost_remaining <= 0 or self.speed_boost_total <= 0:
            return

        ratio = self.speed_boost_remaining / self.speed_boost_total
        ratio = max(0.0, min(1.0, ratio))

        w = 120
        h = 6
        rect = pygame.Rect(0, 0, w, h)
        # etwas über dem Aktionsbalken
        rect.midbottom = (self.rect.centerx, self.rect.top - 14)

        pygame.draw.rect(surface, (30, 30, 30), rect, border_radius=4)
        inner = rect.inflate(-2, -2)
        fill_width = int(inner.width * ratio)
        fill_rect = pygame.Rect(inner.left, inner.top, fill_width, inner.height)
        pygame.draw.rect(surface, (255, 215, 0), fill_rect, border_radius=4)  # Gold/Speed-Farbe

    def draw_stun_bar(self, surface):
        if self.stun_remaining <= 0:
            return

        ratio = self.stun_remaining / ABFUCKEN_STUN_DURATION
        ratio = max(0.0, min(1.0, ratio))

        w = 120
        h = 6
        rect = pygame.Rect(0, 0, w, h)
        # etwas über dem Spieler (über dem Aktions-/Speed-Balken)
        rect.midbottom = (self.rect.centerx, self.rect.top - 22)

        pygame.draw.rect(surface, (30, 0, 0), rect, border_radius=4)
        inner = rect.inflate(-2, -2)
        fill_width = int(inner.width * ratio)
        fill_rect = pygame.Rect(inner.left, inner.top, fill_width, inner.height)
        pygame.draw.rect(surface, (220, 40, 40), fill_rect, border_radius=4)

    def process_special_input(self, direction):
        """
        direction: 'up', 'down', 'left', 'right'
        True zurück, wenn die komplette Sequenz erfolgreich abgeschlossen wurde.
        """
        if not self.special_active or self.special_pattern is None:
            return False
        return self.special_pattern.handle_input(direction)

    def on_bar_full(self, index):
        """Wird aufgerufen, wenn ein Balken von < max auf >= max springt."""
        if index == 1:
            if not self.bar1_full_announced:
                self.current_phrase = self.bar1_full_sentence
                self.phrase_timer = 2.5
                self.bar1_full_announced = True
        elif index == 2:
            if not self.bar2_full_announced:
                self.current_phrase = self.bar2_full_sentence
                self.phrase_timer = 2.5
                self.bar2_full_announced = True

    def apply_speed_boost(self, duration):
        self.speed_boost_total = duration
        self.speed_boost_remaining = duration

    def update_speed_boost(self, dt):
        if self.speed_boost_remaining > 0:
            self.speed_boost_remaining -= dt
            if self.speed_boost_remaining < 0:
                self.speed_boost_remaining = 0.0

    def update_special_video(self, dt):
        """Aktualisiert GIF-Animation für normale Sonderaktionen (nicht Abfucken)."""
        if self.special_type == "abfucken":
            # Abfucken-Video wird global über Game gesteuert
            return

        if not self.special_active or not self.special_type:
            return

        frames = SPECIAL_VIDEO_FRAMES.get(self.special_type)
        durations = SPECIAL_VIDEO_DURATIONS.get(self.special_type)
        if not frames or not durations:
            return

        # Frame-Index sicher halten
        if self.special_video_frame_index >= len(frames):
            self.special_video_frame_index = 0

        self.special_video_time += dt

        # dt kann > Frame-Dauer sein -> ggf. mehrere Frames weiterspringen
        while self.special_video_time >= durations[self.special_video_frame_index]:
            self.special_video_time -= durations[self.special_video_frame_index]
            self.special_video_frame_index = (self.special_video_frame_index + 1) % len(frames)

    def trigger_abfucken_win(self):
        if not self.abfucken_win_phrases:
            return
        self.current_phrase = random.choice(self.abfucken_win_phrases)
        self.phrase_timer = 3.0

    def trigger_abfucken_lose(self):
        if not self.abfucken_lose_phrases:
            return
        self.current_phrase = random.choice(self.abfucken_lose_phrases)
        self.phrase_timer = 3.0


class Game:
    def __init__(self):
        # Dynamische Auflösung: aktueller Monitor (4K, FullHD, 720p etc.)
        info = pygame.display.Info()
        global WINDOW_WIDTH, WINDOW_HEIGHT, PLAYFIELD_WIDTH
        WINDOW_WIDTH, WINDOW_HEIGHT = info.current_w * 0.9, info.current_h * 0.9
        PLAYFIELD_WIDTH = WINDOW_WIDTH - SIDEBAR_WIDTH

        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Alltag von Philipp & Nina")
        self.clock = pygame.time.Clock()

        # Assets laden (Icons, Raumhintergründe, Sonderaktionen)
        self.load_icon_images()
        self.load_room_backgrounds()
        self.load_special_assets()
        self.init_audio_system()
        self.game_state = STATE_MENU

        # Menu
        self.menu_selected_difficulty = "Großes Durcheinander"
        self.menu_selected_speed = "Normal"
        self.apply_speed_preset(self.menu_selected_speed)
        self.input_nina = ""
        self.input_philipp = ""
        self.active_input = None  # "nina" oder "phil"
        self.menu_buttons = []

        # Scoreboard & Instruction
        self.scoreboard_data = load_scoreboard()

        # Spielobjekte
        self.rooms = {}
        self.walls = []
        self.interactive_objects = []

        # Speed-Ups
        self.speedups = []
        self.next_speedup_spawn_time = None

        # Vorgezeichneter Wohnungs-Layer
        self.static_layout_surface = None


        self.player_nina = None
        self.player_philipp = None

        # ESC-Bestätigung
        self.pause_active = False
        self.pause_timestamp = None
        self.pause_total_duration = 0.0

        self.start_time = None
        self.end_time = None

        # Abfucken-Mechanik
        self.abfucken_active = False
        self.abfucken_time_remaining = 0.0
        self.abfucken_cooldown_remaining = ABFUCKEN_COOLDOWN  # direkt nach Start 30s Cooldown
        self.abfucken_hits_nina = 0
        self.abfucken_hits_philipp = 0

        # Abfucken-Video (global, nur einmal abspielen)
        self.abfucken_video_time = 0.0
        self.abfucken_video_frame_index = 0

        # Balken-Zeitverlauf
        self.last_time_update = time.time()

        # Erzeuge UI Buttons im Menü
        self.create_menu_buttons()

        # Anleitung – Scrollposition
        self.instructions_scroll = 0.0


    # -----------------
    # Menü / Buttons
    # -----------------
    def create_menu_buttons(self):
        # Einfach feste Positionen
        btn_w = 260
        btn_h = 40
        cx = WINDOW_WIDTH // 2
        start_y = 180
        gap = 50

        buttons = []
        diff_names = list(DIFFICULTY_SETTINGS.keys())
        for i, diff in enumerate(diff_names):
            rect = pygame.Rect(0, 0, btn_w, btn_h)
            rect.centerx = cx
            rect.top = start_y + i * gap
            buttons.append(("difficulty", diff, rect))

        # Geschwindigkeitsstufen direkt darunter
        speed_gap = 45
        speed_start = start_y + gap * len(diff_names) + 80
        for i, speed_name in enumerate(SPEED_PRESET_ORDER):
            rect = pygame.Rect(0, 0, btn_w, btn_h)
            rect.centerx = cx
            rect.top = speed_start + i * speed_gap
            buttons.append(("speed", speed_name, rect))

        section_bottom = speed_start + speed_gap * len(SPEED_PRESET_ORDER)

        # Scoreboard-Button
        rect_score = pygame.Rect(0, 0, btn_w, btn_h)
        rect_score.centerx = cx
        rect_score.top = section_bottom + 80
        buttons.append(("scoreboard", "Scoreboard", rect_score))

        # Anleitung-Button
        rect_instr = pygame.Rect(0, 0, btn_w, btn_h)
        rect_instr.centerx = cx
        rect_instr.top = rect_score.bottom + 10
        buttons.append(("instructions", "Anleitung", rect_instr))

        # Game-Settings-Button
        rect_settings = pygame.Rect(0, 0, btn_w, btn_h)
        rect_settings.centerx = cx
        rect_settings.top = rect_instr.bottom + 10
        buttons.append(("settings", "Game-Settings", rect_settings))

        # Start-Button
        rect_start = pygame.Rect(0, 0, btn_w + 20, btn_h + 20)
        rect_start.centerx = cx
        rect_start.top = rect_settings.bottom + 80
        buttons.append(("start", "Spiel starten", rect_start))


        self.menu_buttons = buttons

    def apply_speed_preset(self, preset_name):
        preset = SPEED_PRESETS.get(preset_name)
        if not preset:
            return

        global BASE_SPEED
        global NINA_ACTION_TIME_NEAT_TO_MESSY, PHILIPP_ACTION_TIME_MESSY_TO_NEAT

        BASE_SPEED = int(preset.get("BASE_SPEED", DEFAULT_BASE_SPEED))
        NINA_ACTION_TIME_NEAT_TO_MESSY = float(
            preset.get("NINA_ACTION_TIME_NEAT_TO_MESSY", DEFAULT_NINA_ACTION_TIME_NEAT_TO_MESSY)
        )
        PHILIPP_ACTION_TIME_MESSY_TO_NEAT = float(
            preset.get("PHILIPP_ACTION_TIME_MESSY_TO_NEAT", DEFAULT_PHILIPP_ACTION_TIME_MESSY_TO_NEAT)
        )

    # -----------------
    # Spielfeld / Wohnung
    # -----------------
    def setup_apartment(self, difficulty_name):
        self.rooms = {}
        self.walls = []
        self.interactive_objects = []
        self.apartment_walkable_rect = None

        # Fläche für Wohnung (rechts neben Sidebar)
        margin_x = 20
        margin_y_top = 120   # mehr Platz für Namen/Balken oben
        margin_y_bottom = 40

        x0 = SIDEBAR_WIDTH + margin_x
        y0 = margin_y_top
        w = PLAYFIELD_WIDTH - 2 * margin_x
        h = WINDOW_HEIGHT - margin_y_top - margin_y_bottom

        # 3x3 Raster (mittlere Spalte = Flur)
        col_width = w // 3
        row_height = h // 3

        def room_rect(col, row):
            # keine Innenabstände -> Zimmer liegen direkt Wand an Wand
            return pygame.Rect(
                x0 + col * col_width,
                y0 + row * row_height,
                col_width,
                row_height,
            )


        # Räume definieren
        self.rooms["Arbeitszimmer"] = room_rect(0, 0)
        self.rooms["Flur"] = room_rect(1, 0).union(room_rect(1, 1)).union(room_rect(1, 2))
        self.rooms["Sportzimmer"] = room_rect(2, 0)
        self.rooms["Küche"] = room_rect(0, 1)
        self.rooms["Wohnzimmer"] = room_rect(2, 1)
        self.rooms["Schlafzimmer"] = room_rect(0, 2)
        self.rooms["Bad"] = room_rect(2, 2)

        # Wände: alles außerhalb der Räume
        # Wir bauen Wände entlang der Zimmergrenzen, aber lassen Türöffnungen zum Flur
        self.create_walls()

        # Interaktive Objekte pro Zimmer
        self.create_objects()

        # Statische Layer vorbereiten
        self.build_static_layout_surface()

        # Anfangszustand gemäß Schwierigkeit
        ratio_messy = DIFFICULTY_SETTINGS.get(difficulty_name, 0.3)
        self.apply_initial_messy(ratio_messy)

        # Spielerpositionen
        flur = self.rooms["Flur"]
        nina_name = self.input_nina if self.input_nina.strip() else "Nina"
        phil_name = self.input_philipp if self.input_philipp.strip() else "Philipp"

        base_speed_value = BASE_SPEED
        action_multiplier = 1.0

        self.player_nina = Player(
            nina_name,
            flur.centerx - 60,
            flur.centery,
            NINA_COLOR,
            {
                "up": pygame.K_w,
                "down": pygame.K_s,
                "left": pygame.K_a,
                "right": pygame.K_d,
                "action": pygame.K_SPACE,
            },
            is_nina=True,
            base_speed=base_speed_value,
            action_duration_factor=action_multiplier,
        )
        self.player_philipp = Player(
            phil_name,
            flur.centerx + 60,
            flur.centery,
            PHILIPP_COLOR,
            {
                "up": pygame.K_UP,
                "down": pygame.K_DOWN,
                "left": pygame.K_LEFT,
                "right": pygame.K_RIGHT,
                "action": pygame.K_RETURN,
            },
            is_nina=False,
            base_speed=base_speed_value,
            action_duration_factor=action_multiplier,
        )

        # Kopf-Bilder laden und Spielern zuweisen
        nina_head_img, phil_head_img = self.load_head_images()
        if nina_head_img is not None:
            self.player_nina.head_image = nina_head_img
        if phil_head_img is not None:
            self.player_philipp.head_image = phil_head_img

        if self.apartment_walkable_rect is not None:
            self.player_nina.set_movement_bounds(self.apartment_walkable_rect)
            self.player_philipp.set_movement_bounds(self.apartment_walkable_rect)

        self.start_time = time.time()
        self.end_time = None

        # Balken-Zeit
        self.last_time_update = time.time()

        # Speed-Ups zurücksetzen und ersten Spawn planen
        self.speedups = []
        self.schedule_next_speedup()

        # Abfucken zurücksetzen
        self.abfucken_active = False
        self.abfucken_time_remaining = 0.0
        self.abfucken_cooldown_remaining = ABFUCKEN_COOLDOWN  # direkt nach Start 30s Cooldown
        self.abfucken_hits_nina = 0
        self.abfucken_hits_philipp = 0

        # Abfucken-Video zurücksetzen
        self.abfucken_video_time = 0.0
        self.abfucken_video_frame_index = 0

        self.pause_active = False
        self.pause_timestamp = None
        self.pause_total_duration = 0.0
        self.stop_abfucken_loop()
        self.play_main_music()

    def create_walls(self):
        self.walls = []
        thickness = 8
        door_width = 70
        flur = self.rooms["Flur"]

        # Außenwand um die gesamte Wohnung
        min_x = min(r.left for r in self.rooms.values())
        max_x = max(r.right for r in self.rooms.values())
        min_y = min(r.top for r in self.rooms.values())
        max_y = max(r.bottom for r in self.rooms.values())

        outer = pygame.Rect(min_x - 10, min_y - 10, (max_x - min_x) + 20, (max_y - min_y) + 20)
        inner_walkable = outer.inflate(-2 * thickness, -2 * thickness)
        if inner_walkable.width > 0 and inner_walkable.height > 0:
            self.apartment_walkable_rect = inner_walkable
        else:
            self.apartment_walkable_rect = outer.copy()
        # Oben
        self.walls.append(pygame.Rect(outer.left, outer.top, outer.width, thickness))
        # Unten
        self.walls.append(pygame.Rect(outer.left, outer.bottom - thickness, outer.width, thickness))
        # Links
        self.walls.append(pygame.Rect(outer.left, outer.top, thickness, outer.height))
        # Rechts
        self.walls.append(pygame.Rect(outer.right - thickness, outer.top, thickness, outer.height))

        # Räume mit Tür zum Flur
        for name, rect in self.rooms.items():
            if name == "Flur":
                continue

            # Bestimme Seite, an der der Flur liegt
            # Abstand der Mittelpunkte
            dx = flur.centerx - rect.centerx
            dy = flur.centery - rect.centery

            door_side = None
            if abs(dx) > abs(dy):
                # Flur eher links/rechts
                if dx > 0:
                    door_side = "right"   # Flur rechts
                else:
                    door_side = "left"    # Flur links
            else:
                # Flur eher oben/unten
                if dy > 0:
                    door_side = "bottom"  # Flur unten
                else:
                    door_side = "top"     # Flur oben

            # Wände mit Lücke an der Türseite
            if door_side in ("left", "right"):
                # Oben & Unten komplett
                self.walls.append(pygame.Rect(rect.left, rect.top, rect.width, thickness))
                self.walls.append(pygame.Rect(rect.left, rect.bottom - thickness, rect.width, thickness))

                # Linke / rechte Wand mit Tür
                y_center = rect.centery
                door_top = int(y_center - door_width / 2)
                door_bottom = int(y_center + door_width / 2)

                if door_side == "left":
                    # Linke Wand in zwei Segmente aufteilen
                    if door_top > rect.top:
                        self.walls.append(
                            pygame.Rect(rect.left, rect.top, thickness, door_top - rect.top)
                        )
                    if door_bottom < rect.bottom:
                        self.walls.append(
                            pygame.Rect(rect.left, door_bottom, thickness, rect.bottom - door_bottom)
                        )
                    # Rechte Wand komplett
                    self.walls.append(
                        pygame.Rect(rect.right - thickness, rect.top, thickness, rect.height)
                    )
                else:  # right
                    # Rechte Wand in zwei Segmente aufteilen
                    if door_top > rect.top:
                        self.walls.append(
                            pygame.Rect(rect.right - thickness, rect.top, thickness, door_top - rect.top)
                        )
                    if door_bottom < rect.bottom:
                        self.walls.append(
                            pygame.Rect(rect.right - thickness, door_bottom, thickness, rect.bottom - door_bottom)
                        )
                    # Linke Wand komplett
                    self.walls.append(
                        pygame.Rect(rect.left, rect.top, thickness, rect.height)
                    )

            elif door_side in ("top", "bottom"):
                # Links & Rechts komplett
                self.walls.append(pygame.Rect(rect.left, rect.top, thickness, rect.height))
                self.walls.append(pygame.Rect(rect.right - thickness, rect.top, thickness, rect.height))

                # Obere / untere Wand mit Tür
                x_center = rect.centerx
                door_left = int(x_center - door_width / 2)
                door_right = int(x_center + door_width / 2)

                if door_side == "top":
                    # Obere Wand in zwei Segmente
                    if door_left > rect.left:
                        self.walls.append(
                            pygame.Rect(rect.left, rect.top, door_left - rect.left, thickness)
                        )
                    if door_right < rect.right:
                        self.walls.append(
                            pygame.Rect(door_right, rect.top, rect.right - door_right, thickness)
                        )
                    # Untere Wand komplett
                    self.walls.append(
                        pygame.Rect(rect.left, rect.bottom - thickness, rect.width, thickness)
                    )
                else:  # bottom
                    # Untere Wand in zwei Segmente
                    if door_left > rect.left:
                        self.walls.append(
                            pygame.Rect(rect.left, rect.bottom - thickness, door_left - rect.left, thickness)
                        )
                    if door_right < rect.right:
                        self.walls.append(
                            pygame.Rect(door_right, rect.bottom - thickness, rect.right - door_right, thickness)
                        )
                    # Obere Wand komplett
                    self.walls.append(
                        pygame.Rect(rect.left, rect.top, rect.width, thickness)
                    )

    def create_objects(self):
        def add_obj(room, name, relx, rely):
            r = self.rooms[room]
            base_x = r.left + int(r.width * relx)
            base_y = r.top + int(r.height * rely) + 30
            rect = pygame.Rect(base_x, base_y, OBJECT_SIZE, OBJECT_SIZE)

            # Stelle sicher, dass das Objekt im Raum bleibt
            rect.clamp_ip(r)

            # Überlappungen mit anderen Objekten im selben Raum vermeiden
            max_iterations = 200
            step = 10
            iterations = 0
            while iterations < max_iterations:
                overlapping = False
                for o in self.interactive_objects:
                    if o.room == room and o.rect.colliderect(rect):
                        overlapping = True
                        break
                if not overlapping:
                    break

                # Verschiebe nach unten, wenn am Boden dann nach rechts und wieder nach oben
                rect.y += step
                if rect.bottom > r.bottom:
                    rect.y = r.top + 10
                    rect.x += step
                if rect.right > r.right:
                    # Falls gar kein Platz mehr: abbrechen und einfach hier lassen
                    break
                iterations += 1

            self.interactive_objects.append(InteractiveObject(room, name, rect, initial_neat=True))

        # Küche
        add_obj("Küche", "Kochfeld", 0.08, 0.21)
        add_obj("Küche", "Kühlschrank", 0.81, 0.2)
        add_obj("Küche", "Küchentisch", 0.43, 0.57)
        add_obj("Küche", "Spülbecken", 0.48, 0.19)  # extra

        # Flur
        add_obj("Flur", "Schuhregal", 0.08, 0.38)
        add_obj("Flur", "Garderobe", 0.78, 0.15)
        add_obj("Flur", "Ablage", 0.78, 0.38)       # extra

        # Arbeitszimmer
        add_obj("Arbeitszimmer", "Schreibtisch", 0.62, 0.19)
        add_obj("Arbeitszimmer", "Regale", 0.12, 0.13)
        add_obj("Arbeitszimmer", "Papierstapel", 0.28, 0.55)  # extra

        # Schlafzimmer
        add_obj("Schlafzimmer", "Bett", 0.23, 0.35)
        add_obj("Schlafzimmer", "Schrank", 0.75, 0.2)
        add_obj("Schlafzimmer", "Kommode", 0.8, 0.48)
        add_obj("Schlafzimmer", "Nachttisch", 0.44, 0.18)  # extra

        # Bad
        add_obj("Bad", "Dusche", 0.15, 0.12)
        add_obj("Bad", "Badschrank", 0.78, 0.09)
        add_obj("Bad", "Teppich", 0.45, 0.44)
        add_obj("Bad", "Waschbecken", 0.43, 0.12)  # extra

        # Wohnzimmer
        add_obj("Wohnzimmer", "Couch", 0.41, 0.64)
        add_obj("Wohnzimmer", "Wohnzimmertisch", 0.41, 0.39)
        add_obj("Wohnzimmer", "Wohnzimmerregale", 0.07, 0.07)
        add_obj("Wohnzimmer", "TV-Bank", 0.41, 0.1)  # extra

        # Sportzimmer
        add_obj("Sportzimmer", "Hantelbank", 0.12, 0.05)
        add_obj("Sportzimmer", "Yoga-Matten", 0.44, 0.36)
        add_obj("Sportzimmer", "Sportregal", 0.74, 0.04)
        add_obj("Sportzimmer", "Liegebank", 0.05, 0.48)  # extra

    def build_static_layout_surface(self):
        """Zeichnet Räume und Wände einmalig vor, um pro Frame nur noch zu blitten."""
        surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert()
        surface.fill(BG_COLOR)
        self.draw_rooms(surface)
        self.draw_walls_and_doors(surface)
        self.static_layout_surface = surface

    def apply_initial_messy(self, ratio):
        total = len(self.interactive_objects)
        messy_count = int(total * ratio)
        idxs = list(range(total))
        random.shuffle(idxs)
        messy_idxs = idxs[:messy_count]
        for i, obj in enumerate(self.interactive_objects):
            obj.is_neat = not (i in messy_idxs)

    # --------------
    # Spiel-Loop
    # --------------
    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            if dt > FRAME_TIME_CAP:
                dt = FRAME_TIME_CAP
            if self.game_state == STATE_MENU:
                self.handle_menu_events()
                self.draw_menu()
            elif self.game_state == STATE_INSTRUCTIONS:
                self.handle_instructions_events()
                self.draw_instructions()
            elif self.game_state == STATE_SCOREBOARD:
                self.handle_scoreboard_events()
                self.draw_scoreboard()
            elif self.game_state == STATE_SETTINGS:
                self.handle_settings_events()
                self.draw_settings()
            elif self.game_state == STATE_PLAYING:
                self.handle_playing_events(dt)
                if self.game_state != STATE_PLAYING:
                    continue
                if not self.pause_active:
                    self.update_playing(dt)
                self.draw_playing()
            elif self.game_state == STATE_GAME_OVER:
                self.handle_game_over_events()
                self.draw_game_over()

            pygame.display.flip()

    # --------------
    # Event Helpers
    # --------------
    def handle_quit(self, event):
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.game_state == STATE_PLAYING:
                return
            self.game_state = STATE_MENU

    # --------------
    # MENU
    # --------------
    def handle_menu_events(self):
        for event in pygame.event.get():
            self.handle_quit(event)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos

                # Klick auf Eingabefelder?
                nina_rect = pygame.Rect(80, 220, 260, 38)
                phil_rect = pygame.Rect(80, 280, 260, 38)
                if nina_rect.collidepoint(mx, my):
                    self.active_input = "nina"
                elif phil_rect.collidepoint(mx, my):
                    self.active_input = "phil"
                else:
                    self.active_input = None

                # Buttons
                for kind, label, rect in self.menu_buttons:
                    if rect.collidepoint(mx, my):
                        if kind == "difficulty":
                            self.menu_selected_difficulty = label
                        elif kind == "speed":
                            self.menu_selected_speed = label
                            self.apply_speed_preset(label)
                        elif kind == "scoreboard":
                            self.scoreboard_data = load_scoreboard()
                            self.game_state = STATE_SCOREBOARD
                        elif kind == "instructions":
                            self.game_state = STATE_INSTRUCTIONS
                            self.instructions_scroll = 0.0
                        elif kind == "settings":
                            self.game_state = STATE_SETTINGS
                        elif kind == "start":
                            self.setup_apartment(self.menu_selected_difficulty)
                            self.game_state = STATE_PLAYING

            if event.type == pygame.KEYDOWN:
                if self.active_input == "nina":
                    if event.key == pygame.K_BACKSPACE:
                        self.input_nina = self.input_nina[:-1]
                    elif event.key == pygame.K_RETURN:
                        self.active_input = None
                    else:
                        if len(self.input_nina) < 12 and event.unicode.isprintable():
                            self.input_nina += event.unicode
                elif self.active_input == "phil":
                    if event.key == pygame.K_BACKSPACE:
                        self.input_philipp = self.input_philipp[:-1]
                    elif event.key == pygame.K_RETURN:
                        self.active_input = None
                    else:
                        if len(self.input_philipp) < 12 and event.unicode.isprintable():
                            self.input_philipp += event.unicode

    def draw_menu(self):
        self.screen.fill(BG_COLOR)

        # Titel
        draw_text(self.screen, "Alltag von Philipp & Nina", 38, TEXT_COLOR, WINDOW_WIDTH // 2, 60, "center")

        # Name-Eingaben
        draw_text(self.screen, "Spielernamen", 26, TEXT_COLOR, 90, 150, "topleft")

        nina_rect = pygame.Rect(80, 220, 260, 38)
        phil_rect = pygame.Rect(80, 280, 260, 38)

        for rect, label, text, active in [
            (nina_rect, "Nina", self.input_nina or "Nina", self.active_input == "nina"),
            (phil_rect, "Philipp", self.input_philipp or "Philipp", self.active_input == "phil"),
        ]:
            pygame.draw.rect(self.screen, (40, 40, 50), rect, border_radius=6)
            pygame.draw.rect(self.screen, (200, 200, 200) if active else (120, 120, 120), rect, 2, border_radius=6)
            draw_text(self.screen, label, 16, (180, 180, 180), rect.left, rect.top - 20, "topleft")
            draw_text(self.screen, text, 18, TEXT_COLOR, rect.left + 8, rect.centery, "midleft")

        # Schwierigkeit + Buttons
        draw_text(self.screen, "Startvariante", 26, TEXT_COLOR, WINDOW_WIDTH // 2, 150, "center")

        speed_section_top = next(
            (rect.top for kind, label, rect in self.menu_buttons if kind == "speed"),
            None,
        )
        if speed_section_top is not None:
            draw_text(
                self.screen,
                "Geschwindigkeit",
                24,
                TEXT_COLOR,
                WINDOW_WIDTH // 2,
                speed_section_top - 30,
                "center",
            )

        speed_section_top = next(
            (rect.top for kind, label, rect in self.menu_buttons if kind == "scoreboard"),
            None,
        )
        if speed_section_top is not None:
            draw_text(
                self.screen,
                "Weitere Optionen",
                24,
                TEXT_COLOR,
                WINDOW_WIDTH // 2,
                speed_section_top - 30,
                "center",
            )

        for kind, label, rect in self.menu_buttons:
            if kind == "difficulty":
                # Hervorhebung
                if label == self.menu_selected_difficulty:
                    color = (60, 90, 150)
                    border = (80, 140, 255)
                else:
                    color = (50, 50, 60)
                    border = (150, 150, 150)
            elif kind == "speed":
                if label == self.menu_selected_speed:
                    color = (140, 100, 60)
                    border = (255, 200, 0)
                else:
                    color = (50, 50, 60)
                    border = (150, 150, 150)
            elif kind == "start":
                color = (40, 130, 70)
                border = (80, 220, 140)
            else:
                color = (50, 50, 60)
                border = (150, 150, 150)

            pygame.draw.rect(self.screen, color, rect, border_radius=10)
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=10)
            font_size = 20
            font_bold = False
            if kind == "start":
                font_size = 24
                font_bold = True
            draw_text(self.screen, label, font_size, TEXT_COLOR, rect.centerx, rect.centery, "center", bold=font_bold)

        draw_text(self.screen, "ESC: Spiel beenden", 16, (180, 180, 180), WINDOW_WIDTH - 10, WINDOW_HEIGHT - 10, "bottomright")

    # --------------
    # INSTRUCTIONS
    # --------------
    def handle_instructions_events(self):
        for event in pygame.event.get():
            self.handle_quit(event)

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_RETURN):
                    self.game_state = STATE_MENU
                elif event.key in (pygame.K_DOWN, pygame.K_PAGEDOWN):
                    self.scroll_instructions(3 * INSTRUCTION_LINE_HEIGHT)
                elif event.key in (pygame.K_UP, pygame.K_PAGEUP):
                    self.scroll_instructions(-3 * INSTRUCTION_LINE_HEIGHT)
                elif event.key == pygame.K_HOME:
                    self.instructions_scroll = 0.0
                elif event.key == pygame.K_END:
                    self.instructions_scroll = self.get_instructions_max_scroll()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Mausrad: 4 = hoch, 5 = runter
                if event.button == 4:
                    self.scroll_instructions(-2 * INSTRUCTION_LINE_HEIGHT)
                elif event.button == 5:
                    self.scroll_instructions(2 * INSTRUCTION_LINE_HEIGHT)


    def draw_instructions(self):
        self.screen.fill(BG_COLOR)

        # Haupttitel
        title_font = pygame.font.SysFont(FONT_NAME, 40, bold=True)
        subtitle_font = pygame.font.SysFont(FONT_NAME, 18, bold=False)

        title_surf = title_font.render("Spielanleitung", True, TEXT_COLOR)
        title_rect = title_surf.get_rect(center=(WINDOW_WIDTH // 2, 40))
        self.screen.blit(title_surf, title_rect)

        subtitle_surf = subtitle_font.render("Steuerung, Mechaniken & Tipps", True, (200, 200, 220))
        subtitle_rect = subtitle_surf.get_rect(center=(WINDOW_WIDTH // 2, 72))
        self.screen.blit(subtitle_surf, subtitle_rect)

        # Textbereiche
        x_left = 80

        h1_font = pygame.font.SysFont(FONT_NAME, 24, bold=True)
        h2_font = pygame.font.SysFont(FONT_NAME, 20, bold=True)
        body_font = pygame.font.SysFont(FONT_NAME, 20, bold=False)

        layout, _ = self._build_instruction_layout()
        visible_top = INSTRUCTIONS_START_Y
        visible_bottom = WINDOW_HEIGHT - INSTRUCTIONS_BOTTOM_MARGIN

        for text, style, relative_y in layout:
            line_top = visible_top + relative_y - self.instructions_scroll
            line_bottom = line_top + INSTRUCTION_LINE_HEIGHT

            if line_bottom < visible_top:
                continue
            if line_top > visible_bottom:
                break

            line_y = int(round(line_top))

            if style == "h1":
                font = h1_font
                color = (230, 230, 245)
                shadow = h1_font.render(text, True, (0, 0, 0))
                shadow_rect = shadow.get_rect(topleft=(x_left + 1, line_y + 1))
                self.screen.blit(shadow, shadow_rect)
                surf = font.render(text, True, color)
                rect = surf.get_rect(topleft=(x_left, line_y))
                self.screen.blit(surf, rect)

            elif style == "h2":
                font = h2_font
                color = (210, 210, 235)
                surf = font.render(text, True, color)
                rect = surf.get_rect(topleft=(x_left, line_y))
                self.screen.blit(surf, rect)

            elif style == "bullet":
                font = body_font
                color = TEXT_COLOR
                bullet_text = "• " + text
                surf = font.render(bullet_text, True, color)
                rect = surf.get_rect(topleft=(x_left + 20, line_y))
                self.screen.blit(surf, rect)

            else:
                font = body_font
                color = TEXT_COLOR
                surf = font.render(text, True, color)
                rect = surf.get_rect(topleft=(x_left, line_y))
                self.screen.blit(surf, rect)

        # Scroll-Hinweis unten rechts
        hint_font = pygame.font.SysFont(FONT_NAME, 16, bold=False)
        hint_text = "Scrollen: ↑/↓ · PageUp/PageDown · Mausrad  |  Zurück: ESC / Backspace / Enter"
        hint_surf = hint_font.render(hint_text, True, (180, 180, 190))
        hint_rect = hint_surf.get_rect(bottomright=(WINDOW_WIDTH - 20, WINDOW_HEIGHT - 10))
        self.screen.blit(hint_surf, hint_rect)


    def _build_instruction_layout(self):
        """Berechnet die vertikale Position jeder Zeile anhand der Abstands-Variablen."""
        layout = []
        y = 0.0
        offset_after_previous = 0.0

        for text, style in INSTRUCTION_LINES:
            y += offset_after_previous

            if style == "h1":
                y += INSTRUCTION_H1_SPACING_BEFORE
            elif style == "h2":
                y += INSTRUCTION_H2_SPACING_BEFORE

            layout.append((text, style, y))

            offset_after_previous = INSTRUCTION_LINE_HEIGHT
            if style == "h1":
                offset_after_previous += INSTRUCTION_H1_SPACING_AFTER
            elif style == "h2":
                offset_after_previous += INSTRUCTION_H2_SPACING_AFTER
            else:
                offset_after_previous += INSTRUCTION_BODY_SPACING

        total_height = 0.0
        if layout:
            total_height = layout[-1][2] + INSTRUCTION_LINE_HEIGHT
        return layout, total_height




    # --------------
    # SCOREBOARD
    # --------------
    def handle_scoreboard_events(self):
        for event in pygame.event.get():
            self.handle_quit(event)


    def draw_scoreboard(self):
        self.screen.fill(BG_COLOR)
        draw_text(self.screen, "Scoreboard", 36, TEXT_COLOR, WINDOW_WIDTH // 2, 40, "center")

        headers = ["Zeit (s)", "Nina-Name", "Nina Unordnung", "Phil-Name", "Phil Aufräumen", "Datum/Zeit"]
        x_positions = [60, 130, 300, 460, 630, 820]

        # Header
        for x, h in zip(x_positions, headers):
            draw_text(self.screen, h, 18, (180, 180, 220), x, 90, "topleft")

        y = 120
        for entry in reversed(self.scoreboard_data[-10:]):
            values = [
                f"{entry.get('duration', 0):.1f}",
                entry.get("nina_name", ""),
                str(entry.get("nina_changed", 0)),
                entry.get("phil_name", ""),
                str(entry.get("phil_changed", 0)),
                entry.get("timestamp", ""),
            ]
            for x, v in zip(x_positions, values):
                draw_text(self.screen, v, 18, TEXT_COLOR, x, y, "topleft")
            y += 26
            if y > WINDOW_HEIGHT - 40:
                break

        draw_text(self.screen, "Zurück: ESC / Backspace / Enter", 18, (180, 180, 180), WINDOW_WIDTH - 20, WINDOW_HEIGHT - 10, "bottomright")

    # --------------
    # PLAYING
    # --------------
    def handle_playing_events(self, dt):
        events = pygame.event.get()
        keys = pygame.key.get_pressed()

        for event in events:
            self.handle_quit(event)

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.pause_active:
                    self.resume_from_pause()
                else:
                    self.enter_pause()
                continue

            if self.pause_active:
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_RETURN, pygame.K_y):
                        self.resume_from_pause()
                    elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE, pygame.K_n):
                        self._finalize_pause_timing()
                        self.pause_active = False
                        self.stop_all_game_audio()
                        self.game_state = STATE_MENU
                        return
                continue

            if event.type == pygame.KEYDOWN:
                # 1) Wenn Abfucken aktiv: nur Hits zählen, keine anderen Aktionen
                if self.abfucken_active:
                    if event.key == pygame.K_SPACE:      # Nina Aktionstaste
                        self.abfucken_hits_nina += 1
                    elif event.key == pygame.K_RETURN:   # Philipp Aktionstaste
                        self.abfucken_hits_philipp += 1
                    # keine weitere Verarbeitung dieses KEYDOWN
                    continue

                # 2) Abfucken starten, falls möglich
                can_start_abfucken = (
                    not self.abfucken_active
                    and self.abfucken_cooldown_remaining <= 0
                    and self.players_are_close_for_abfucken()
                )

                if can_start_abfucken and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    self.start_abfucken()
                    # dieser Tastendruck dient nur zum Start, keine anderen Effekte
                    continue

                # 3) Sonderaktionen-Eingabe (Pfeilketten) nur, wenn kein Abfucken läuft
                self.handle_special_input_key(event.key)

            if self.pause_active:
                return

        if self.pause_active:
            return

        # Spieler-Update (Bewegung) – wird in Player.update bei special_active oder stun geblockt
        self.player_nina.update(dt, keys, self.walls)
        self.player_philipp.update(dt, keys, self.walls)

        # Objektaktionen & Sonderaktionen starten – aber nur, wenn kein Abfucken läuft
        if not self.abfucken_active:
            self.handle_object_actions(dt, keys)

        # Balken tick (Langeweile, Hunger)
        now = time.time()
        dtt = now - self.last_time_update
        self.last_time_update = now
        prev_nina_bar2 = self.player_nina.bar2_value
        self.player_nina.bar2_value = min(
            BAR_MAX,
            self.player_nina.bar2_value + BAR_INCREASE_PER_SEC_NINA_BORED * dtt
        )
        if prev_nina_bar2 < BAR_MAX <= self.player_nina.bar2_value:
            self.player_nina.on_bar_full(2)

        prev_phil_bar2 = self.player_philipp.bar2_value
        self.player_philipp.bar2_value = min(
            BAR_MAX,
            self.player_philipp.bar2_value + BAR_INCREASE_PER_SEC_PHIL_HUNGRY * dtt
        )
        if prev_phil_bar2 < BAR_MAX <= self.player_philipp.bar2_value:
            self.player_philipp.on_bar_full(2)

        # Check Game Over
        if all(obj.is_neat for obj in self.interactive_objects):
            self.end_game()

    def handle_object_actions(self, dt, keys):
        # Distanzen
        def can_interact(player, obj):
            # Spielerradius vs Icon
            px, py = player.rect.center
            ix, iy = obj.icon_pos
            dist_sq = (px - ix)**2 + (py - iy)**2
            return dist_sq < (70 ** 2)

        # Nina
        nina_action_pressed = keys[self.player_nina.key_scheme["action"]]
        if not self.player_nina.special_active:
            if nina_action_pressed:
                # Wenn sie gerade nicht an einem Objekt arbeitet -> neues suchen
                if self.player_nina.current_action_obj is None:
                    candidates = [
                        obj for obj in self.interactive_objects
                        if obj.is_neat and can_interact(self.player_nina, obj)
                    ]
                    if candidates:
                        target = min(candidates, key=lambda o: (self.player_nina.rect.centerx - o.icon_pos[0])**2 +
                                                              (self.player_nina.rect.centery - o.icon_pos[1])**2)
                        self.player_nina.start_object_action(target)
                else:
                    # Fortschritt
                    completed = self.player_nina.update_object_action(dt)
                    if completed:
                        self.play_sfx("nina_mess")
            else:
                # Taste los -> Aktion abbrechen
                self.player_nina.cancel_object_action()

        # Philipp
        phil_action_pressed = keys[self.player_philipp.key_scheme["action"]]
        if not self.player_philipp.special_active:
            if phil_action_pressed:
                if self.player_philipp.current_action_obj is None:
                    candidates = [
                        obj for obj in self.interactive_objects
                        if not obj.is_neat and can_interact(self.player_philipp, obj)
                    ]
                    if candidates:
                        target = min(candidates, key=lambda o: (self.player_philipp.rect.centerx - o.icon_pos[0])**2 +
                                                              (self.player_philipp.rect.centery - o.icon_pos[1])**2)
                        self.player_philipp.start_object_action(target)
                else:
                    completed = self.player_philipp.update_object_action(dt)
                    if completed:
                        self.play_sfx("philipp_clean")
            else:
                self.player_philipp.cancel_object_action()

        # Sonderaktiver Start (wenn Balken voll und an richtiger Stelle)
        self.handle_special_action_trigger(self.player_nina, nina_action_pressed)
        self.handle_special_action_trigger(self.player_philipp, phil_action_pressed)

    def handle_special_action_trigger(self, player, action_pressed):
        if not action_pressed:
            return
        if player.special_active:
            return

        # Prüfen, ob Balken voll und an richtiger Position
        if player.is_nina:
            # Überanstrengung -> Chillen auf Couch im Wohnzimmer
            # Langeweile -> Instagram im Schlafzimmer-Bett
            if player.bar1_value >= BAR_MAX:
                couch = self.get_object_by_name("Couch")
                if couch and self.is_player_near_object(player, couch):
                    player.start_special_action("chillen", couch)
            elif player.bar2_value >= BAR_MAX:
                bett = self.get_object_by_name("Bett")
                if bett and self.is_player_near_object(player, bett):
                    player.start_special_action("instagram", bett)
        else:
            # Perfektionismus -> Programmieren am Schreibtisch
            # Hunger -> Essen am Kochfeld/Herd
            if player.bar1_value >= BAR_MAX:
                desk = self.get_object_by_name("Schreibtisch")
                if desk and self.is_player_near_object(player, desk):
                    player.start_special_action("programmieren", desk)
            elif player.bar2_value >= BAR_MAX:
                herd = self.get_object_by_name("Kochfeld")
                if herd and self.is_player_near_object(player, herd):
                    player.start_special_action("essen", herd)

    def get_object_by_name(self, name):
        for obj in self.interactive_objects:
            if obj.name == name:
                return obj
        return None

    def is_player_near_object(self, player, obj, radius=80):
        px, py = player.rect.center
        ix, iy = obj.icon_pos
        return (px - ix)**2 + (py - iy)**2 < radius**2

    def update_playing(self, dt):
        # Speed-Up Spawn
        if self.next_speedup_spawn_time is not None and time.time() >= self.next_speedup_spawn_time:
            self.spawn_speedup()

        # Speed-Up Aufsammeln
        for player in (self.player_nina, self.player_philipp):
            if player is None or player.speed_boost_remaining > 0:
                continue
            for speedup in self.speedups[:]:
                if player.rect.colliderect(speedup.rect):
                    player.apply_speed_boost(SPEEDUP_DURATION)
                    self.speedups.remove(speedup)
                    self.play_sfx("speedup")
                    break

        # Abfucken-Cooldown runterzählen
        if self.abfucken_cooldown_remaining > 0:
            self.abfucken_cooldown_remaining -= dt
            if self.abfucken_cooldown_remaining < 0:
                self.abfucken_cooldown_remaining = 0.0

        # Laufendes Abfucken herunterzählen
        if self.abfucken_active:
            self.abfucken_time_remaining -= dt
            if self.abfucken_time_remaining <= 0:
                self.finish_abfucken()

            # Abfucken-Video aktualisieren
            self.update_abfucken_video(dt)

        # GIF-Animation der Sonderaktionen aktualisieren
        self.player_nina.update_special_video(dt)
        self.player_philipp.update_special_video(dt)

    def draw_rooms(self, target_surface=None):
        surface = target_surface if target_surface is not None else self.screen
        for name, rect in self.rooms.items():
            # Grundfarbe
            pygame.draw.rect(surface, ROOM_BG, rect)

            # Raumhintergrund-Bild (optional)
            bg_surf = ROOM_BACKGROUND_SURFACES.get(name)
            if bg_surf is not None:
                scaled = pygame.transform.smoothscale(bg_surf, (rect.width, rect.height))
                surface.blit(scaled, rect.topleft)

            # Rahmen
            pygame.draw.rect(surface, (80, 80, 90), rect, 2)

            # Raumname: größer, fett, mit schwarzem Schatten
            font = pygame.font.SysFont(FONT_NAME, 22, bold=True)

            # eigentlicher Text
            txt_surf = font.render(name, True, (230, 230, 240), (80, 80, 80))
            txt_rect = txt_surf.get_rect()
            txt_rect.midtop = (rect.centerx, rect.top + 16)

            surface.blit(txt_surf, txt_rect)

    def draw_walls_and_doors(self, target_surface=None):
        surface = target_surface if target_surface is not None else self.screen
        # Wände
        for w in self.walls:
            pygame.draw.rect(surface, (50, 50, 50), w)

    def draw_sidebar(self):
        sidebar_rect = pygame.Rect(0, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT)
        pygame.draw.rect(self.screen, SIDEBAR_BG, sidebar_rect)

        draw_text(self.screen, "Wohnungsstatus", 24, TEXT_COLOR, 16, 12, "topleft")
        draw_text(self.screen, "Gegenstände", 18, (190, 190, 210), 16, 46, "topleft")

        y = 70
        items_sorted = sorted(self.interactive_objects, key=lambda o: (o.room, o.name))
        for obj in items_sorted:
            status = "OK" if obj.is_neat else "Chaos"
            color = (100, 220, 100) if obj.is_neat else (230, 100, 100)

            draw_text(self.screen, f"{obj.room}: {obj.name}", 14, TEXT_COLOR, 16, y, "topleft")
            draw_text(self.screen, status, 14, color, SIDEBAR_WIDTH - 16, y, "topright")
            y += 20
            if y > WINDOW_HEIGHT - 40:
                break

    def draw_player_bars(self):
        # Nina links oben
        x = SIDEBAR_WIDTH + 30
        y = 10
        draw_text(self.screen, self.player_nina.name, 18, NINA_COLOR, x, y, "topleft")
        y += 45

        self.draw_single_bar(self.player_nina.bar1_name, self.player_nina.bar1_value, BAR_MAX,
                             (x, y, 220, 12), NINA_BAR_COLOR_1)
        y += 30
        self.draw_single_bar(self.player_nina.bar2_name, self.player_nina.bar2_value, BAR_MAX,
                             (x, y, 220, 12), NINA_BAR_COLOR_2)

        # Philipp rechts oben
        x = WINDOW_WIDTH - 295
        y = 10
        draw_text(self.screen, self.player_philipp.name, 18, PHILIPP_COLOR, x, y, "topleft")
        y += 45

        self.draw_single_bar(self.player_philipp.bar1_name, self.player_philipp.bar1_value, BAR_MAX,
                             (x, y, 220, 12), PHILIPP_BAR_COLOR_1)
        y += 30
        self.draw_single_bar(self.player_philipp.bar2_name, self.player_philipp.bar2_value, BAR_MAX,
                             (x, y, 220, 12), PHILIPP_BAR_COLOR_2)

    def draw_single_bar(self, label, value, max_value, rect_tuple, color):
        x, y, w, h = rect_tuple
        rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(self.screen, HEALTH_BAR_BG, rect, border_radius=4)
        inner = rect.inflate(-2, -2)
        ratio = max(0.0, min(1.0, value / max_value))
        fill_width = int(inner.width * ratio)
        fill_rect = pygame.Rect(inner.left, inner.top, fill_width, inner.height)

        if value >= max_value:
            # Blink-Effekt bei vollem Balken
            t = pygame.time.get_ticks() / 200.0  # je kleiner, desto schneller
            phase = int(t) % 2

            if phase == 0:
                blink_color = (
                    min(255, color[0] + 80),
                    min(255, color[1] + 80),
                    min(255, color[2] + 80),
                )
            else:
                blink_color = color

            pygame.draw.rect(self.screen, blink_color, fill_rect, border_radius=4)
            # Extra-Outline für mehr „Alarm“-Effekt
            pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=6)
        else:
            pygame.draw.rect(self.screen, color, fill_rect, border_radius=4)

        draw_text(self.screen, label, 14, (220, 220, 220), rect.left, rect.top - 18, "topleft")

    def draw_special_icons(self):
        # Blink-Phase
        t = pygame.time.get_ticks() / 250.0
        phase = int(t) % 2
        alpha = 255 if phase == 0 else 80

        def draw_special_icon_at(obj, action_key):
            icon_surf = SPECIAL_ICON_SURFACES.get(action_key)
            if icon_surf is not None:
                # etwas skalieren
                max_size = 32
                iw, ih = icon_surf.get_size()
                scale = min(max_size / iw, max_size / ih, 1.0)
                new_size = (int(iw * scale), int(ih * scale))
                scaled = pygame.transform.smoothscale(icon_surf, new_size)
                surf = scaled.copy()
                surf.set_alpha(alpha)

                rect = surf.get_rect()
                # über dem Objekt
                rect.midbottom = (obj.rect.centerx, obj.rect.top - 6)
                self.screen.blit(surf, rect)
            else:
                # Fallback: kleines blinkendes Quadrat, falls kein Icon vorhanden
                rect = pygame.Rect(0, 0, 18, 18)
                rect.center = (obj.rect.centerx, obj.rect.top - 12)
                color = (255, 200, 0) if phase == 0 else (150, 100, 0)
                pygame.draw.rect(self.screen, color, rect, border_radius=4)
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=4)

        # Nina: Chillen / Instagram
        if self.player_nina.bar1_value >= BAR_MAX:
            couch = self.get_object_by_name("Couch")
            if couch:
                draw_special_icon_at(couch, "chillen")
        if self.player_nina.bar2_value >= BAR_MAX:
            bett = self.get_object_by_name("Bett")
            if bett:
                draw_special_icon_at(bett, "instagram")

        # Philipp: Programmieren / Essen
        if self.player_philipp.bar1_value >= BAR_MAX:
            desk = self.get_object_by_name("Schreibtisch")
            if desk:
                draw_special_icon_at(desk, "programmieren")
        if self.player_philipp.bar2_value >= BAR_MAX:
            herd = self.get_object_by_name("Kochfeld")
            if herd:
                draw_special_icon_at(herd, "essen")

    def draw_interactive_icons_highlight(self):
        # Leuchtende Ringe um Icons, wenn Spieler nahe und Zustand passend
        def can_interact(player, obj):
            px, py = player.rect.center
            ix, iy = obj.icon_pos
            dist_sq = (px - ix)**2 + (py - iy)**2
            if dist_sq > (80 ** 2):
                return False
            if player.is_nina and obj.is_neat:
                return True
            if (not player.is_nina) and (not obj.is_neat):
                return True
            return False

        for obj in self.interactive_objects:
            if can_interact(self.player_nina, obj) or can_interact(self.player_philipp, obj):
                obj.draw_icon_highlight(self.screen)

    def draw_playing(self):
        if self.static_layout_surface is not None:
            self.screen.blit(self.static_layout_surface, (0, 0))
        else:
            self.screen.fill(BG_COLOR)
            playfield_rect = pygame.Rect(SIDEBAR_WIDTH, 0, PLAYFIELD_WIDTH, WINDOW_HEIGHT)
            pygame.draw.rect(self.screen, BG_COLOR, playfield_rect)
            self.draw_rooms()
            self.draw_walls_and_doors()

        self.draw_sidebar()

        # Objekte
        for obj in self.interactive_objects:
            obj.draw(self.screen)

        # Speed-Ups
        for su in self.speedups:
            su.draw(self.screen)

        self.draw_interactive_icons_highlight()
        self.draw_special_icons()

        # Abfucken-Bereit-Icons
        self.draw_abfucken_ready_icons()

        # Spieler
        self.player_nina.draw(self.screen)
        self.player_philipp.draw(self.screen)

        # Aktionsbalken
        self.player_nina.draw_action_bar(self.screen)
        self.player_philipp.draw_action_bar(self.screen)

        # Speed-Up-Balken
        self.player_nina.draw_speed_boost_bar(self.screen)
        self.player_philipp.draw_speed_boost_bar(self.screen)

        # Stun-Balken nach Abfucken
        self.player_nina.draw_stun_bar(self.screen)
        self.player_philipp.draw_stun_bar(self.screen)

        # Spezialaktionen UI (Pfeilkette)
        if self.player_nina.special_active and self.player_nina.special_pattern:
            self.player_nina.special_pattern.draw(self.screen, self.player_nina.rect.centerx, self.player_nina.rect.top - 70)

        if self.player_philipp.special_active and self.player_philipp.special_pattern:
            self.player_philipp.special_pattern.draw(self.screen, self.player_philipp.rect.centerx, self.player_philipp.rect.top - 70)

        # Sonderaktions-Videos (Platzhalter)
        self.draw_special_videos()

        # Abfucken-Hit-Counter über Spielern
        self.draw_abfucken_hit_counts()

        self.draw_player_bars()
        self.draw_abfucken_bar()

        if self.pause_active:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))

            box = pygame.Rect(0, 0, 520, 180)
            box.center = (SIDEBAR_WIDTH + (PLAYFIELD_WIDTH // 2), WINDOW_HEIGHT // 2)
            pygame.draw.rect(self.screen, (30, 30, 40), box, border_radius=12)
            pygame.draw.rect(self.screen, (200, 200, 220), box, 2, border_radius=12)

            draw_text(self.screen, "Spiel pausiert", 32, TEXT_COLOR,
                      box.centerx, box.top + 36, "center")
            draw_text(self.screen, "ENTER oder ESC = Weiter spielen", 22, (220, 220, 220),
                      box.centerx, box.centery - 4, "center")
            draw_text(self.screen, "BACKSPACE = Zurück ins Hauptmenü", 20, (200, 200, 200),
                      box.centerx, box.centery + 36, "center")

        draw_text(self.screen, "ESC: Pause", 16, (180, 180, 180), WINDOW_WIDTH - 10, WINDOW_HEIGHT - 8, "bottomright")
    # --------------
    # GAME OVER
    # --------------
    def end_game(self):
        self._finalize_pause_timing()
        self.pause_active = False
        if self.end_time is None:
            self.end_time = time.time()

            duration = self.get_active_game_duration()
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

            entry = {
                "duration": duration,
                "nina_name": self.player_nina.name,
                "nina_changed": self.player_nina.objects_changed_count,
                "phil_name": self.player_philipp.name,
                "phil_changed": self.player_philipp.objects_changed_count,
                "timestamp": timestamp,
            }

            scores = load_scoreboard()
            scores.append(entry)
            save_scoreboard(scores)
            self.scoreboard_data = scores

        self.stop_all_game_audio()
        self.play_sfx("game_over")
        self.game_state = STATE_GAME_OVER

    def get_active_game_duration(self):
        if self.start_time is None:
            return 0.0
        end_time = self.end_time if self.end_time is not None else time.time()
        duration = end_time - self.start_time - self.pause_total_duration
        return max(0.0, duration)

    def handle_game_over_events(self):
        for event in pygame.event.get():
            self.handle_quit(event)
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_BACKSPACE, pygame.K_ESCAPE):
                    self.game_state = STATE_MENU

    def draw_game_over(self):
        self.screen.fill(BG_COLOR)
        draw_text(self.screen, "Wohnung aufgeräumt!", 38, TEXT_COLOR, WINDOW_WIDTH // 2, 80, "center")

        duration = self.get_active_game_duration()

        draw_text(self.screen, f"Philipp braucht jetzt erstmal Pause...", 26, PHILIPP_COLOR, WINDOW_WIDTH // 2, 130, "center")

        y = 190
        draw_text(self.screen, f"Dauer der Unordnung: {duration:.1f} Sekunden", 24, TEXT_COLOR, WINDOW_WIDTH // 2, y, "center")
        y += 40

        draw_text(self.screen, f"Nina ({self.player_nina.name}) unordentlich gemacht: {self.player_nina.objects_changed_count}", 22, NINA_COLOR, WINDOW_WIDTH // 2, y, "center")
        y += 30
        draw_text(self.screen, f"Philipp ({self.player_philipp.name}) aufgeräumt: {self.player_philipp.objects_changed_count}", 22, PHILIPP_COLOR, WINDOW_WIDTH // 2, y, "center")

        y += 50
        draw_text(self.screen, "Ergebnis wurde im Scoreboard gespeichert.", 18, (200, 200, 220), WINDOW_WIDTH // 2, y, "center")

        y += 40
        draw_text(self.screen, "ENTER / BACKSPACE / ESC: Zurück ins Menü", 20, (180, 180, 180), WINDOW_WIDTH // 2, y, "center")

    def load_icon_images(self):
        global OBJECT_ICON_SURFACES
        OBJECT_ICON_SURFACES = {}
        for name, filename in OBJECT_ICON_FILES.items():
            path = os.path.join(ASSET_DIR, ICON_SUBDIR, filename)
            if not os.path.exists(path):
                continue
            try:
                img = pygame.image.load(path).convert_alpha()
                OBJECT_ICON_SURFACES[name] = img
            except Exception as e:
                print(f"Fehler beim Laden des Objekt-Icons für {name}: {e}")

    def load_room_backgrounds(self):
        global ROOM_BACKGROUND_SURFACES
        ROOM_BACKGROUND_SURFACES = {}
        for name, filename in ROOM_BACKGROUND_FILES.items():
            path = os.path.join(ASSET_DIR, ROOM_BG_SUBDIR, filename)
            if not os.path.exists(path):
                continue
            try:
                img = pygame.image.load(path).convert()
                ROOM_BACKGROUND_SURFACES[name] = img
            except Exception as e:
                print(f"Fehler beim Laden des Raum-Backgrounds für {name}: {e}")

    def load_special_assets(self):
        global SPECIAL_ICON_SURFACES, SPECIAL_VIDEO_SURFACES
        SPECIAL_ICON_SURFACES = {}
        SPECIAL_VIDEO_SURFACES = {}

        # Icons für Sonderaktionen
        icon_dir = os.path.join(ASSET_DIR, SPECIAL_ICON_SUBDIR)
        if not os.path.isdir(icon_dir):
            print(f"[WARN] Special-Icon-Verzeichnis existiert nicht: {icon_dir}")
        else:
            for key, filename in SPECIAL_ICON_FILES.items():
                path = os.path.join(icon_dir, filename)
                if not os.path.exists(path):
                    print(f"[INFO] Special-Icon-Datei nicht gefunden für '{key}': {path}")
                    continue
                try:
                    img = pygame.image.load(path).convert_alpha()
                    SPECIAL_ICON_SURFACES[key] = img
                except Exception as e:
                    print(f"[ERROR] Fehler bei Special-Icon '{key}': {e} (Pfad: {path})")

        # GIF-Animationen für Sonderaktionen laden
        global SPECIAL_VIDEO_FRAMES, SPECIAL_VIDEO_DURATIONS
        SPECIAL_VIDEO_FRAMES = {}
        SPECIAL_VIDEO_DURATIONS = {}

        video_dir = os.path.join(ASSET_DIR, SPECIAL_VIDEO_SUBDIR)
        if not os.path.isdir(video_dir):
            print(f"[WARN] Special-Video-Verzeichnis existiert nicht: {video_dir}")
        else:
            for key, filename in SPECIAL_VIDEO_GIF_FILES.items():
                path = os.path.join(video_dir, filename)
                if not os.path.exists(path):
                    print(f"[INFO] Special-Video-GIF nicht gefunden für '{key}': {path}")
                    continue

                frames, durations = load_gif_frames(path)
                if not frames:
                    print(f"[WARN] Keine Frames im Special-Video '{key}' geladen.")
                    continue

                SPECIAL_VIDEO_FRAMES[key] = frames
                SPECIAL_VIDEO_DURATIONS[key] = durations
                print(f"[OK] Special-Video '{key}' geladen: {len(frames)} Frames")


        # Speed-Up Icon
        global SPEEDUP_ICON_SURFACE
        SPEEDUP_ICON_SURFACE = None
        speedup_path = os.path.join(ASSET_DIR, ICON_SUBDIR, SPEEDUP_ICON_FILE)
        if not os.path.exists(speedup_path):
            print(f"[INFO] Speed-Up-Icon-Datei nicht gefunden: {speedup_path}")
        else:
            try:
                SPEEDUP_ICON_SURFACE = pygame.image.load(speedup_path).convert_alpha()
            except Exception as e:
                print(f"[ERROR] Fehler beim Laden des Speed-Up-Icons: {e} (Pfad: {speedup_path})")

    def init_audio_system(self):
        self.audio_available = False
        self.sfx = {}
        self.music_paths = {}
        self.music_state = "stopped"
        self.music_paused = False
        self.abfucken_channel = None
        self.abfucken_loop_paused = False
        self.audio_dir = os.path.join(ASSET_DIR, AUDIO_SUBDIR)

        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            pygame.mixer.set_num_channels(24)
            self.audio_available = True
        except pygame.error as e:
            print(f"[WARN] Audio konnte nicht initialisiert werden: {e}")
            return

        self.load_audio_assets()

    def load_audio_assets(self):
        if not self.audio_available:
            return

        main_path = os.path.join(self.audio_dir, MAIN_MUSIC_FILE)
        if os.path.exists(main_path):
            self.music_paths["main"] = main_path
        else:
            print(f"[INFO] Game-Loop-Musik nicht gefunden: {main_path}")

        self.sfx = {}
        for key, filename in SFX_FILES.items():
            path = os.path.join(self.audio_dir, filename)
            if not os.path.exists(path):
                print(f"[INFO] Audio-Datei fehlt für '{key}': {path}")
                continue
            try:
                self.sfx[key] = pygame.mixer.Sound(path)
            except pygame.error as e:
                print(f"[WARN] Konnte Sound '{key}' nicht laden: {e}")

    def play_main_music(self):
        if not self.audio_available:
            return
        path = self.music_paths.get("main")
        if not path or not os.path.exists(path):
            return
        if self.music_state == "main" and not self.music_paused:
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play(-1)
            self.music_state = "main"
            self.music_paused = False
        except pygame.error as e:
            print(f"[WARN] Musik konnte nicht abgespielt werden: {e}")

    def stop_music(self):
        if not self.audio_available:
            return
        pygame.mixer.music.stop()
        self.music_state = "stopped"
        self.music_paused = False

    def pause_music(self):
        if not self.audio_available:
            return
        if self.music_state == "stopped" or self.music_paused:
            return
        pygame.mixer.music.pause()
        self.music_paused = True

    def resume_music(self):
        if not self.audio_available:
            return
        if not self.music_paused:
            return
        pygame.mixer.music.unpause()
        self.music_paused = False

    def play_sfx(self, key):
        if not self.audio_available:
            return
        sound = self.sfx.get(key)
        if sound is None:
            return
        sound.play()

    def start_abfucken_loop(self):
        if not self.audio_available:
            return
        loop_sound = self.sfx.get("abfucken_loop")
        if loop_sound is None:
            return
        if self.abfucken_channel and self.abfucken_channel.get_busy():
            return
        self.pause_music()
        channel = loop_sound.play(loops=-1)
        if channel:
            self.abfucken_channel = channel
            self.abfucken_loop_paused = False

    def stop_abfucken_loop(self):
        if self.abfucken_channel:
            self.abfucken_channel.stop()
            self.abfucken_channel = None
        self.abfucken_loop_paused = False

    def pause_abfucken_loop(self):
        if self.abfucken_channel and self.abfucken_channel.get_busy():
            self.abfucken_channel.pause()
            self.abfucken_loop_paused = True

    def resume_abfucken_loop(self):
        if self.abfucken_channel and self.abfucken_loop_paused:
            self.abfucken_channel.unpause()
        self.abfucken_loop_paused = False

    def stop_all_game_audio(self):
        self.stop_abfucken_loop()
        self.stop_music()

    def enter_pause(self):
        if self.pause_active:
            return
        self.pause_active = True
        self.pause_timestamp = time.time()
        self.pause_music()
        self.pause_abfucken_loop()

    def resume_from_pause(self):
        if not self.pause_active:
            return
        self._finalize_pause_timing()
        self.pause_active = False
        if self.abfucken_active and self.abfucken_channel:
            self.resume_abfucken_loop()
        else:
            self.resume_music()

    def _finalize_pause_timing(self):
        if self.pause_timestamp is None:
            return
        resume_time = time.time()
        paused_duration = max(0.0, resume_time - self.pause_timestamp)
        self.pause_total_duration += paused_duration
        self.pause_timestamp = None

        if self.last_time_update is not None:
            self.last_time_update += paused_duration

        if self.next_speedup_spawn_time is not None:
            self.next_speedup_spawn_time += paused_duration

    def handle_special_input_key(self, key):
        # Nina: WASD -> Pfeilrichtungen
        if self.player_nina and self.player_nina.special_active:
            direction = None
            if key == pygame.K_w:
                direction = "up"
            elif key == pygame.K_s:
                direction = "down"
            elif key == pygame.K_a:
                direction = "left"
            elif key == pygame.K_d:
                direction = "right"

            if direction is not None:
                finished = self.player_nina.process_special_input(direction)
                if finished:
                    sfx_key = None
                    if self.player_nina.special_type == "chillen":
                        self.player_nina.bar1_value = 0.0
                        self.player_nina.bar1_full_announced = False
                        sfx_key = "special_chillen"
                    elif self.player_nina.special_type == "instagram":
                        self.player_nina.bar2_value = 0.0
                        self.player_nina.bar2_full_announced = False
                        sfx_key = "special_instagram"
                    self.player_nina.trigger_special_phrase(self.player_nina.special_type)
                    self.player_nina.cancel_special_action()
                    if sfx_key:
                        self.play_sfx(sfx_key)


        # Philipp: Pfeiltasten -> Pfeilrichtungen
        if self.player_philipp and self.player_philipp.special_active:
            direction = None
            if key == pygame.K_UP:
                direction = "up"
            elif key == pygame.K_DOWN:
                direction = "down"
            elif key == pygame.K_LEFT:
                direction = "left"
            elif key == pygame.K_RIGHT:
                direction = "right"

            if direction is not None:
                finished = self.player_philipp.process_special_input(direction)
                if finished:
                    sfx_key = None
                    if self.player_philipp.special_type == "programmieren":
                        self.player_philipp.bar1_value = 0.0
                        self.player_philipp.bar1_full_announced = False
                        sfx_key = "special_programmieren"
                    elif self.player_philipp.special_type == "essen":
                        self.player_philipp.bar2_value = 0.0
                        self.player_philipp.bar2_full_announced = False
                        sfx_key = "special_essen"
                    self.player_philipp.trigger_special_phrase(self.player_philipp.special_type)
                    self.player_philipp.cancel_special_action()
                    if sfx_key:
                        self.play_sfx(sfx_key)

    def handle_settings_events(self):
        for event in pygame.event.get():
            self.handle_quit(event)
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_RETURN):
                    self.game_state = STATE_MENU
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                self.handle_settings_click(mx, my)

    def handle_settings_click(self, mx, my):
        global BASE_SPEED
        global NINA_ACTION_TIME_NEAT_TO_MESSY, PHILIPP_ACTION_TIME_MESSY_TO_NEAT
        global BAR_INCREASE_PER_ACTION, BAR_INCREASE_PER_SEC_NINA_BORED, BAR_INCREASE_PER_SEC_PHIL_HUNGRY
        global BAR_MAX, SPECIAL_REQUIRED_STREAK
        global SPEEDUP_FREQUENCY, SPEEDUP_DURATION
        global ABFUCKEN_DURATION, ABFUCKEN_COOLDOWN, ABFUCKEN_DISTANCE_THRESHOLD, ABFUCKEN_STUN_DURATION
        global ACTION_AREA_ALPHA



        # Geometrie exakt wie in draw_settings
        start_y = 120
        row_height = 40
        x_start = 140
        button_w = 32
        button_h = 28

        for idx, (var_name, label, vmin, vmax, step, is_int) in enumerate(SETTINGS_DEFINITIONS):
            x = x_start
            y = start_y + idx * row_height

            # Label sitzt nur zur Deko, brauchen wir hier nicht

            # Minus-Button: selbe Berechnung wie in draw_settings
            x_minus = x + 300
            minus_rect = pygame.Rect(x_minus, y, button_w, button_h)

            # Wert in der Mitte (nicht klickbar)
            x_value_center = x_minus + 60  # du hast x += 60 vor dem Wert

            # Plus-Button
            x_plus = x_value_center + 30
            plus_rect = pygame.Rect(x_plus, y, button_w, button_h)

            # Klick prüfen
            if minus_rect.collidepoint(mx, my) or plus_rect.collidepoint(mx, my):
                current_value = globals()[var_name]
                delta = -step if minus_rect.collidepoint(mx, my) else step
                new_value = max(vmin, min(vmax, current_value + delta))
                if is_int:
                    new_value = int(new_value)
                globals()[var_name] = new_value
                break

    def draw_settings(self):
        self.screen.fill(BG_COLOR)
        draw_text(self.screen, "Game-Settings", 36, TEXT_COLOR, WINDOW_WIDTH // 2, 40, "center")
        draw_text(self.screen, "(Wirksam für neue Runden ab dem nächsten Spielstart)", 18,
                  (200, 200, 220), WINDOW_WIDTH // 2, 80, "center")

        start_y = 120
        row_height = 40
        x_start = 140
        value_x = WINDOW_WIDTH // 2 + 40
        button_w = 32
        button_h = 28

        for idx, (var_name, label, vmin, vmax, step, is_int) in enumerate(SETTINGS_DEFINITIONS):
            x = x_start

            y = start_y + idx * row_height

            # Label
            draw_text(self.screen, label, 20, TEXT_COLOR, x_start, y + button_h // 2, "midleft")

            x += 300

            # Minus-Button
            minus_rect = pygame.Rect(x, y, button_w, button_h)
            pygame.draw.rect(self.screen, (60, 60, 70), minus_rect, border_radius=6)
            pygame.draw.rect(self.screen, (200, 200, 200), minus_rect, 2, border_radius=6)
            draw_text(self.screen, "-", 20, TEXT_COLOR, minus_rect.centerx, minus_rect.centery, "center")

            x += 60

            # aktueller Wert
            value = globals()[var_name]
            value_str = f"{int(value)}" if isinstance(value, int) or is_int else f"{value:.1f}"
            draw_text(self.screen, value_str, 20, (180, 220, 180),
                      x, y + button_h // 2, "center")

            x += 30

            # Plus-Button
            plus_rect = pygame.Rect(x, y, button_w, button_h)
            pygame.draw.rect(self.screen, (60, 60, 70), plus_rect, border_radius=6)
            pygame.draw.rect(self.screen, (200, 200, 200), plus_rect, 2, border_radius=6)
            draw_text(self.screen, "+", 20, TEXT_COLOR, plus_rect.centerx, plus_rect.centery, "center")



        draw_text(self.screen, "Zurück: ESC / Backspace / Enter", 18,
                  (180, 180, 180), WINDOW_WIDTH - 20, WINDOW_HEIGHT - 10, "bottomright")

    def schedule_next_speedup(self):
        # zufälliges Intervall, modifiziert durch SPEEDUP_FREQUENCY
        # größere Häufigkeit -> kürzere Intervalle
        base_interval = random.uniform(SPEEDUP_MIN_INTERVAL, SPEEDUP_MAX_INTERVAL)
        interval = base_interval / max(0.1, SPEEDUP_FREQUENCY)
        self.next_speedup_spawn_time = time.time() + interval

    def spawn_speedup(self):
        # zufällig einen Raum wählen
        if not self.rooms:
            return
        room_name, room_rect = random.choice(list(self.rooms.items()))

        # Flur ist auch okay, sonst nur echte Räume
        # (hier einfach alle Räume inklusive Flur)
        size = 32
        max_tries = 50
        for _ in range(max_tries):
            x = random.randint(room_rect.left + 10, room_rect.right - size - 10)
            y = random.randint(room_rect.top + 10, room_rect.bottom - size - 10)
            rect = pygame.Rect(x, y, size, size)

            # nicht in Wände hinein
            if any(rect.colliderect(w) for w in self.walls):
                continue
            # nicht direkt auf einem interaktiven Objekt
            if any(rect.colliderect(o.rect) for o in self.interactive_objects):
                continue

            self.speedups.append(SpeedUpPickup(rect))
            break

        self.schedule_next_speedup()

    def draw_special_videos(self):
        # 1) Abfucken-Video global (einmalig), falls aktiv
        if self.abfucken_active:
            frames = SPECIAL_VIDEO_FRAMES.get("abfucken")
            if frames and self.player_nina and self.player_philipp:
                frame_index = min(self.abfucken_video_frame_index, len(frames) - 1)
                surf = frames[frame_index]

                max_w = 260
                max_h = 160
                iw, ih = surf.get_size()
                scale = min(max_w / iw, max_h / ih, 1.0)
                new_size = (int(iw * scale), int(ih * scale))
                scaled = pygame.transform.smoothscale(surf, new_size)

                # Mittelpunkt horizontal zwischen den Spielern,
                # vertikal so, dass das GIF 10px über dem höheren Kopf endet.
                nina_top = self.player_nina.head_rect.top
                phil_top = self.player_philipp.head_rect.top
                y_bottom = min(nina_top, phil_top) - 10
                x_center = (self.player_nina.head_rect.centerx + self.player_philipp.head_rect.centerx) / 2

                rect = scaled.get_rect()
                rect.midbottom = (int(x_center), int(y_bottom))
                self.screen.blit(scaled, rect)

        # 2) Normale Sonderaktionen pro Spieler (chillen, instagram, programmieren, essen)
        for player in (self.player_nina, self.player_philipp):
            if not player.special_active or not player.special_type:
                continue
            if player.special_type == "abfucken":
                # Abfucken-Video wird oben bereits global gezeichnet
                continue

            frames = SPECIAL_VIDEO_FRAMES.get(player.special_type)
            if not frames:
                continue

            frame_index = player.special_video_frame_index % len(frames)
            surf = frames[frame_index]

            max_w = 260
            max_h = 160
            iw, ih = surf.get_size()
            scale = min(max_w / iw, max_h / ih, 1.0)
            new_size = (int(iw * scale), int(ih * scale))
            scaled = pygame.transform.smoothscale(surf, new_size)

            rect = scaled.get_rect()
            rect.bottom = player.rect.top - HEAD_SIZE[1] - 20
            rect.centerx = player.rect.centerx
            self.screen.blit(scaled, rect)

    def load_head_images(self):
        # Optional: in assets/heads/ oder direkt in assets/ suchen
        head_dir = ASSET_DIR  # oder os.path.join(ASSET_DIR, "heads")

        nina_path = os.path.join(head_dir, NINA_HEAD_FILE)
        phil_path = os.path.join(head_dir, PHILIPP_HEAD_FILE)

        nina_img = None
        phil_img = None

        if os.path.exists(nina_path):
            try:
                raw = pygame.image.load(nina_path).convert_alpha()
                nina_img = create_oval_masked_head(raw, HEAD_SIZE)
            except Exception as e:
                print(f"[ERROR] Fehler beim Laden des Nina-Kopf-Bildes: {e} (Pfad: {nina_path})")
        else:
            print(f"[INFO] Nina-Kopf-Bild nicht gefunden: {nina_path}")

        if os.path.exists(phil_path):
            try:
                raw = pygame.image.load(phil_path).convert_alpha()
                phil_img = create_oval_masked_head(raw, HEAD_SIZE)
            except Exception as e:
                print(f"[ERROR] Fehler beim Laden des Philipp-Kopf-Bildes: {e} (Pfad: {phil_path})")
        else:
            print(f"[INFO] Philipp-Kopf-Bild nicht gefunden: {phil_path}")

        return nina_img, phil_img

    def players_are_close_for_abfucken(self):
        if not self.player_nina or not self.player_philipp:
            return False
        dx = self.player_nina.rect.centerx - self.player_philipp.rect.centerx
        dy = self.player_nina.rect.centery - self.player_philipp.rect.centery
        dist_sq = dx * dx + dy * dy
        return dist_sq <= ABFUCKEN_DISTANCE_THRESHOLD * ABFUCKEN_DISTANCE_THRESHOLD

    def start_abfucken(self):
        # andere Aktionen abbrechen
        for p in (self.player_nina, self.player_philipp):
            p.cancel_object_action()
            if p.special_active:
                p.cancel_special_action()

        # Abfucken-Status setzen
        self.abfucken_active = True
        self.abfucken_time_remaining = ABFUCKEN_DURATION
        self.abfucken_cooldown_remaining = ABFUCKEN_COOLDOWN
        self.abfucken_hits_nina = 0
        self.abfucken_hits_philipp = 0

        # Beide Spieler in einen gemeinsamen "abfucken"-Spezialzustand versetzen
        for p in (self.player_nina, self.player_philipp):
            p.special_active = True
            p.special_type = "abfucken"
            p.special_target_object = None
            p.special_pattern = None
            p.special_video_time = 0.0
            p.special_video_frame_index = 0

        # Abfucken-Video-Animation resetten
        self.abfucken_video_time = 0.0
        self.abfucken_video_frame_index = 0

        self.start_abfucken_loop()

    def finish_abfucken(self):
        self.abfucken_active = False
        self.abfucken_time_remaining = 0.0

        # Spezialzustand beenden
        for p in (self.player_nina, self.player_philipp):
            p.special_active = False
            p.special_type = None
            p.special_target_object = None
            p.special_pattern = None

        # Gewinner/Verlierer ermitteln
        nina_hits = self.abfucken_hits_nina
        phil_hits = self.abfucken_hits_philipp

        winner = None
        loser = None
        if nina_hits > phil_hits:
            winner = self.player_nina
            loser = self.player_philipp
        elif phil_hits > nina_hits:
            winner = self.player_philipp
            loser = self.player_nina

        if winner is not None and loser is not None:
            winner.trigger_abfucken_win()
            loser.trigger_abfucken_lose()
            loser.stun_remaining = ABFUCKEN_STUN_DURATION

        self.stop_abfucken_loop()
        if not self.pause_active:
            self.resume_music()

    def draw_abfucken_bar(self):
        # Bar im Zentrum überhalb des Spielfeldes
        cx = SIDEBAR_WIDTH + PLAYFIELD_WIDTH // 2
        y = 85
        w = 260
        h = 12
        rect = pygame.Rect(0, 0, w, h)
        rect.midtop = (cx, y)

        pygame.draw.rect(self.screen, (40, 40, 50), rect, border_radius=6)
        inner = rect.inflate(-2, -2)

        if self.abfucken_active:
            # Bar zeigt verbleibende Abfucken-Dauer
            ratio = self.abfucken_time_remaining / ABFUCKEN_DURATION
            label = "Abfucken läuft"
            color = (255, 120, 0)
        elif self.abfucken_cooldown_remaining > 0:
            # Bar zeigt Cooldown
            ratio = self.abfucken_cooldown_remaining / ABFUCKEN_COOLDOWN
            label = "Abfucken Cooldown"
            color = (180, 180, 200)
        else:
            # bereit: Balken voll + gelb blinkend
            ratio = 1.0
            label = "Abfucken bereit"

            t = pygame.time.get_ticks() / 200.0
            phase = int(t) % 2
            if phase == 0:
                color = (255, 230, 0)
            else:
                color = (200, 170, 0)

        ratio = max(0.0, min(1.0, ratio))
        fill_width = int(inner.width * ratio)
        if fill_width > 0:
            fill_rect = pygame.Rect(inner.left, inner.top, fill_width, inner.height)
            pygame.draw.rect(self.screen, color, fill_rect, border_radius=4)

        draw_text(self.screen, label, 16, (230, 230, 230), rect.centerx, rect.bottom - 32, "midtop")

    def draw_abfucken_ready_icons(self):
        if self.abfucken_active:
            return
        if self.abfucken_cooldown_remaining > 0:
            return
        if not self.players_are_close_for_abfucken():
            return

        icon_surf = SPECIAL_ICON_SURFACES.get("abfucken")
        t = pygame.time.get_ticks() / 250.0
        phase = int(t) % 2
        alpha = 255 if phase == 0 else 80

        for player in (self.player_nina, self.player_philipp):
            if icon_surf is not None:
                max_size = 32
                iw, ih = icon_surf.get_size()
                scale = min(max_size / iw, max_size / ih, 1.0)
                new_size = (int(iw * scale), int(ih * scale))
                scaled = pygame.transform.smoothscale(icon_surf, new_size)
                surf = scaled.copy()
                surf.set_alpha(alpha)
                rect = surf.get_rect()
                # Icon über dem Kopf
                rect.midbottom = (player.head_rect.centerx, player.head_rect.top - 6)
                self.screen.blit(surf, rect)
            else:
                # Fallback: blinkendes Quadrat über dem Kopf
                rect = pygame.Rect(0, 0, 20, 20)
                rect.center = (player.head_rect.centerx, player.head_rect.top - 12)
                color = (255, 0, 255) if phase == 0 else (160, 0, 160)
                pygame.draw.rect(self.screen, color, rect, border_radius=4)
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=4)
                draw_text(self.screen, "A", 14, (255, 255, 255),
                          rect.centerx, rect.centery, "center")

    def draw_abfucken_hit_counts(self):
        if not self.abfucken_active:
            return

        # Nina – Counter über dem Kopf
        nina_head_top = self.player_nina.head_rect.top
        draw_text(
            self.screen,
            str(self.abfucken_hits_nina),
            22,
            (255, 255, 255),
            self.player_nina.head_rect.centerx,
            nina_head_top - 4,
            "midbottom",
        )

        # Philipp – Counter über dem Kopf
        phil_head_top = self.player_philipp.head_rect.top
        draw_text(
            self.screen,
            str(self.abfucken_hits_philipp),
            22,
            (255, 255, 255),
            self.player_philipp.head_rect.centerx,
            phil_head_top - 4,
            "midbottom",
        )

    def update_abfucken_video(self, dt):
        """Aktualisiert die GIF-Animation für Abfucken (global, loopend während Abfucken)."""
        if not self.abfucken_active:
            return

        frames = SPECIAL_VIDEO_FRAMES.get("abfucken")
        durations = SPECIAL_VIDEO_DURATIONS.get("abfucken")
        if not frames or not durations:
            return

        # Falls Index aus dem Ruder ist, zurücksetzen
        if self.abfucken_video_frame_index >= len(frames):
            self.abfucken_video_frame_index = 0

        self.abfucken_video_time += dt

        # dt kann größer als eine Frame-Dauer sein -> ggf. mehrere Frames weiterspringen
        while self.abfucken_video_time >= durations[self.abfucken_video_frame_index]:
            self.abfucken_video_time -= durations[self.abfucken_video_frame_index]
            self.abfucken_video_frame_index += 1
            if self.abfucken_video_frame_index >= len(frames):
                # wieder von vorne beginnen -> loop
                self.abfucken_video_frame_index = 0

    def get_instructions_max_scroll(self):
        _, total_height = self._build_instruction_layout()
        visible_height = WINDOW_HEIGHT - INSTRUCTIONS_BOTTOM_MARGIN - INSTRUCTIONS_START_Y
        max_scroll = max(0.0, total_height - visible_height)
        return float(max_scroll)

    def scroll_instructions(self, delta):
        max_scroll = self.get_instructions_max_scroll()
        self.instructions_scroll = max(0.0, min(self.instructions_scroll + delta, max_scroll))



if __name__ == "__main__":
    game = Game()
    game.run()
