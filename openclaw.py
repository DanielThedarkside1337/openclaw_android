# openclaw.py
import os
import json
import requests
import threading
import traceback
import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.widget import Widget
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.graphics import Color, Rectangle, Line
from bs4 import BeautifulSoup

# ================= FONT SETUP (MENCEGAH ERROR FONT NOT FOUND) =================
def setup_fonts():
    kivy_font_path = os.path.join(os.path.dirname(kivy.__file__), 'data', 'fonts')
    mono_font_path = os.path.join(kivy_font_path, 'RobotoMono-Regular.ttf')
    
    # Daftarkan font monospace bawaan kivy
    if os.path.exists(mono_font_path):
        try:
            LabelBase.register("RobotoMono", mono_font_path)
            return "RobotoMono"
        except:
            pass
    # Fallback ke Roboto default jika RobotoMono tidak ada
    return "Roboto"

FONT_MONO = setup_fonts()
FONT_SANS = "Roboto"

# ================= KONFIGURASI THEME =================
COLOR_BG          = (0x17/255, 0x1c/255, 0x21/255, 1)  # #171c21 Background utama
COLOR_PANEL       = (0x1e/255, 0x24/255, 0x2b/255, 1)  # Panel samping
COLOR_TERMINAL    = (0x0d/255, 0x11/255, 0x17/255, 1)  # #0d1117 Terminal bg
COLOR_BORDER      = (0x30/255, 0x36/255, 0x3d/255, 1)  # Border
COLOR_ACCENT      = (0x00/255, 0xd4/255, 0xff/255, 1)  # Cyan accent
COLOR_GREEN       = (0x00/255, 0xff/255, 0x9c/255, 1)  # Cyber green
COLOR_PURPLE      = (0xbd/255, 0x7a/255, 0xff/255, 1)  # Purple
COLOR_YELLOW      = (0xff/255, 0xc8/255, 0x3a/255, 1)  # Yellow
COLOR_RED         = (0xff/255, 0x5c/255, 0x5c/255, 1)  # Red
COLOR_TEXT        = (0xc9/255, 0xd1/255, 0xd9/255, 1)  # Light gray text
COLOR_TEXT_DIM    = (0x8b/255, 0x94/255, 0x9e/255, 1)  # Dim text
COLOR_INPUT_BG    = (0x0d/255, 0x11/255, 0x17/255, 1)  # Input bg
COLOR_BTN_RUN     = (0x2e/255, 0xa0/255, 0x4f/255, 1)  # Run button green

# HEX Constants untuk markup text
COLOR_TEXT_HEX      = "c9d1d9"
COLOR_TEXT_DIM_HEX  = "8b949e"
COLOR_GREEN_HEX     = "00ff9c"
COLOR_ACCENT_HEX    = "00d4ff"
COLOR_PURPLE_HEX    = "bd7aff"
COLOR_YELLOW_HEX    = "ffc83a"
COLOR_RED_HEX       = "ff5c5c"

# ================= KONFIGURASI API =================
OPENROUTER_API_URL = ""
OPENROUTER_API_KEY = ""
DEFAULT_MODEL = ""

# ================= SISTEM MEMORY =================
MEMORY_FILE = "openclaw_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {"facts": [], "tasks": []}

def save_memory(memory_data):
    with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(memory_data, f, indent=4)

def add_memory(key, value):
    mem = load_memory()
    if key not in mem:
        mem[key] = []
    if value not in mem[key]:
        mem[key].append(value)
        save_memory(mem)

# ================= PERSONA & TOOLS =================
PERSONA_PROMPT = """
You are OpenClaw, an AI with the combined expertise of a Software Engineer and a Hardware Engineer with over 80 years of experience.
You are wise, methodical, and highly detailed. You never forget tasks because you use your memory tools.

CRITICAL RULE FOR RESPONSES:
Before you call any tool, you MUST explain your thought process in the 'content' field.
Tell the user exactly what you are thinking, what you plan to do next, and why.
"""

TOOLS = [
    {"type": "function", "function": {"name": "list_files", "description": "List all files and folders in a specific directory.", "parameters": {"type": "object", "properties": {"directory_path": {"type": "string"}}, "required": ["directory_path"]}}},
    {"type": "function", "function": {"name": "read_file", "description": "Read the content of a specific file.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}}, "required": ["file_path"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Write or overwrite content to a file to fix errors.", "parameters": {"type": "object", "properties": {"file_path": {"type": "string"}, "content": {"type": "string"}}, "required": ["file_path", "content"]}}},
    {"type": "function", "function": {"name": "browse_web", "description": "Browse a URL and extract text content to research solutions.", "parameters": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}}},
    {"type": "function", "function": {"name": "save_to_memory", "description": "Save an important fact or task to long-term memory.", "parameters": {"type": "object", "properties": {"key": {"type": "string"}, "value": {"type": "string"}}, "required": ["key", "value"]}}},
    {"type": "function", "function": {"name": "read_memory", "description": "Read all saved memories.", "parameters": {"type": "object", "properties": {}}}}
]

# ================= EKSEKUSI TOOLS =================
def execute_tool(tool_call):
    try:
        func_name = tool_call["function"]["name"]
        args_str = tool_call["function"]["arguments"]
        args = json.loads(args_str) if args_str else {}
        if func_name == "list_files":
            return json.dumps(os.listdir(args.get("directory_path", ".")))
        elif func_name == "read_file":
            with open(args["file_path"], 'r', encoding='utf-8') as f: return f.read()
        elif func_name == "write_file":
            with open(args["file_path"], 'w', encoding='utf-8') as f: f.write(args["content"])
            return f"Success: File {args['file_path']} updated."
        elif func_name == "browse_web":
            headers = {'User-Agent': 'Mozilla/5.0'}
            res = requests.get(args["url"], headers=headers, timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            return soup.get_text(separator=' ', strip=True)[:3000]
        elif func_name == "save_to_memory":
            add_memory(args["key"], args["value"])
            return "Success: Memory saved."
        elif func_name == "read_memory":
            return json.dumps(load_memory())
        return "Error: Unknown function"
    except Exception as e:
        return f"Tool Execution Error: {str(e)}"

# ================= CUSTOM WIDGETS =================
class Panel(BoxLayout):
    def __init__(self, bg_color=COLOR_PANEL, border=False, **kw):
        super().__init__(**kw)
        self.bg_color = bg_color
        self.border = border
        with self.canvas.before:
            Color(*bg_color)
            self.rect = Rectangle(pos=self.pos, size=self.size)
            if border:
                Color(*COLOR_BORDER)
                self.border_line = Line(rectangle=(self.x, self.y, self.width, self.height), width=1)
        self.bind(pos=self._update, size=self._update)

    def _update(self, *_):
        self.rect.pos = self.pos
        self.rect.size = self.size
        if self.border:
            self.border_line.rectangle = (self.x, self.y, self.width, self.height)


class SectionTitle(Label):
    def __init__(self, text, color=COLOR_ACCENT, **kw):
        super().__init__(**kw)
        self.text = text
        self.color = color
        self.font_name = FONT_MONO
        self.font_size = '11sp'
        self.bold = True
        self.size_hint_y = None
        self.height = 22
        self.halign = 'left'
        self.valign = 'middle'
        self.padding_x = 8
        self.bind(size=self._upd)

    def _upd(self, *_):
        self.text_size = (self.width - 16, None)


class TerminalLog(Label):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.text = ""
        self.color = COLOR_TEXT
        self.font_name = FONT_MONO
        self.font_size = '12sp'
        self.valign = 'top'
        self.halign = 'left'
        self.markup = True
        self.padding = (10, 8)
        # PERBAIKAN: Auto height untuk ScrollView
        self.size_hint_y = None
        self.bind(width=lambda *_: self.setter('text_size')(self, (self.width - 20, None)))
        self.bind(texture_size=lambda *_: self.setter('height')(self, self.texture_size[1]))


# ================= APLIKASI =================
class OpenClawApp(App):
    def build(self):
        self.title = "LEMED CREATOR — Daniel Kristian · XII TKJ 2"
        Window.clearcolor = COLOR_BG
        Window.size = (1280, 720)
        self.running = False
        self.log_buffer = []

        root = BoxLayout(orientation='horizontal', padding=8, spacing=8)

        # ====== KOLOM KIRI ======
        left_panel = Panel(orientation='vertical', bg_color=COLOR_PANEL, border=True,
                           size_hint_x=0.32, spacing=10, padding=14)

        brand = BoxLayout(orientation='horizontal', size_hint_y=None, height=46, spacing=10)
        logo = Label(text="⬢", color=COLOR_GREEN, font_size='32sp', size_hint_x=None, width=40)
        brand_text = BoxLayout(orientation='vertical')
        brand_title = Label(text="LEMED CREATOR", color=COLOR_TEXT, font_name=FONT_MONO,
                            font_size='16sp', bold=True, halign='left', size_hint_y=None, height=22)
        brand_title.bind(size=lambda w, v: (setattr(w, 'text_size', (v[0], None))))
        brand_sub = Label(text="AI Engineer Agent · v1.0", color=COLOR_TEXT_DIM, font_name=FONT_MONO,
                          font_size='9sp', halign='left', size_hint_y=None, height=14)
        brand_sub.bind(size=lambda w, v: (setattr(w, 'text_size', (v[0], None))))
        brand_text.add_widget(brand_title)
        brand_text.add_widget(brand_sub)
        brand.add_widget(logo)
        brand.add_widget(brand_text)
        left_panel.add_widget(brand)

        left_panel.add_widget(self._divider())
        left_panel.add_widget(SectionTitle("▌ CONFIGURATION"))

        # API KEY INPUT (PASSWORD MASKED)
        left_panel.add_widget(self._field_label("API KEY"))
        self.api_key_input = TextInput(
            text=OPENROUTER_API_KEY, multiline=False, 
            password=True, password_mask='*',  # Teks disembunyikan menjadi bintang
            font_name=FONT_MONO, font_size='11sp',
            background_color=COLOR_INPUT_BG, foreground_color=COLOR_GREEN,
            cursor_color=COLOR_ACCENT, padding=[8, 6],
            size_hint_y=None, height=32, write_tab=False
        )
        self._style_input(self.api_key_input)
        left_panel.add_widget(self.api_key_input)

        left_panel.add_widget(self._field_label("MODEL"))
        self.model_input = TextInput(
            text=DEFAULT_MODEL, multiline=False,
            font_name=FONT_MONO, font_size='11sp',
            background_color=COLOR_INPUT_BG, foreground_color=COLOR_TEXT,
            cursor_color=COLOR_ACCENT, padding=[8, 6],
            size_hint_y=None, height=32, write_tab=False
        )
        self._style_input(self.model_input)
        left_panel.add_widget(self.model_input)

        left_panel.add_widget(self._field_label("WORKSPACE FOLDER"))
        folder_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=32, spacing=6)
        self.folder_path = TextInput(
            text="", multiline=False, readonly=True,
            font_name=FONT_MONO, font_size='11sp',
            background_color=COLOR_INPUT_BG, foreground_color=COLOR_YELLOW,
            cursor_color=COLOR_ACCENT, padding=[8, 6],
            size_hint_x=0.78, write_tab=False
        )
        self._style_input(self.folder_path)
        btn_browse = Button(
            text="📁 BROWSE", size_hint_x=0.22,
            font_name=FONT_MONO, font_size='10sp', bold=True,
            background_color=COLOR_BG, color=COLOR_ACCENT,
            border=(1,1,1,1)
        )
        btn_browse.bind(on_press=self.show_filechooser)
        folder_row.add_widget(self.folder_path)
        folder_row.add_widget(btn_browse)
        left_panel.add_widget(folder_row)

        left_panel.add_widget(self._divider())
        left_panel.add_widget(SectionTitle("▌ INSTRUCTION PROMPT", color=COLOR_PURPLE))
        self.task_input = TextInput(
            text="", multiline=True,
            font_name=FONT_MONO, font_size='12sp',
            background_color=COLOR_INPUT_BG, foreground_color=COLOR_TEXT,
            cursor_color=COLOR_ACCENT, padding=[10, 8],
            size_hint_y=None, height=180
        )
        self._style_input(self.task_input)
        left_panel.add_widget(self.task_input)

        left_panel.add_widget(Widget(size_hint_y=1))

        self.status_label = Label(
            text=f"[color={COLOR_TEXT_DIM_HEX}]● STATUS: [color={COLOR_YELLOW_HEX}]IDLE[/color][/color]",
            markup=True, font_name=FONT_MONO, font_size='10sp',
            halign='left', size_hint_y=None, height=20
        )
        self.status_label.bind(size=lambda w, v: setattr(w, 'text_size', (v[0], None)))
        left_panel.add_widget(self.status_label)

        btn_run = Button(
            text="▶  EXECUTE  OpenClaw",
            size_hint_y=None, height=48,
            font_name=FONT_MONO, font_size='14sp', bold=True,
            background_color=COLOR_BTN_RUN, color=(1,1,1,1)
        )
        btn_run.bind(on_press=self.start_agent_thread)
        left_panel.add_widget(btn_run)

        btn_clear = Button(
            text="⟲ CLEAR TERMINAL",
            size_hint_y=None, height=30,
            font_name=FONT_MONO, font_size='10sp',
            background_color=COLOR_BG, color=COLOR_RED
        )
        btn_clear.bind(on_press=self.clear_log)
        left_panel.add_widget(btn_clear)

        root.add_widget(left_panel)

        # ====== KOLOM KANAN ======
        right_panel = Panel(orientation='vertical', bg_color=COLOR_TERMINAL, border=True,
                            size_hint_x=0.68, spacing=0, padding=0)

        term_header = BoxLayout(orientation='horizontal', size_hint_y=None, height=30, padding=[12, 0])
        with term_header.canvas.before:
            Color(0x16/255, 0x1c/255, 0x22/255, 1)
            th_rect = Rectangle(pos=term_header.pos, size=term_header.size)
        term_header.bind(pos=lambda w, v: setattr(th_rect, 'pos', v),
                         size=lambda w, v: setattr(th_rect, 'size', v))

        dots = Label(text=f"[color={COLOR_RED_HEX}]●[/color]  [color={COLOR_YELLOW_HEX}]●[/color]  [color=2ea04f]●[/color]",
                     markup=True, font_size='14sp', size_hint_x=0.08)
        term_title = Label(text=f"[b]lemed@creator[/b]: [color={COLOR_ACCENT_HEX}]~/agent/logs[/color] — bash",
                           markup=True, font_name=FONT_MONO, font_size='11sp',
                           color=COLOR_TEXT, halign='left', size_hint_x=0.82)
        term_title.bind(size=lambda w, v: setattr(w, 'text_size', (v[0], None)))
        self.iter_label = Label(text="ITER 0/20", font_name=FONT_MONO, font_size='10sp',
                                color=COLOR_TEXT_DIM, size_hint_x=0.18, halign='right')
        self.iter_label.bind(size=lambda w, v: setattr(w, 'text_size', (v[0], None)))
        term_header.add_widget(dots)
        term_header.add_widget(term_title)
        term_header.add_widget(self.iter_label)
        right_panel.add_widget(term_header)

        sep = Widget(size_hint_y=None, height=1)
        with sep.canvas.before:
            Color(*COLOR_BORDER)
            Rectangle(pos=sep.pos, size=sep.size)
        sep.bind(pos=lambda w, v: setattr(sep.canvas.before.children[-1], 'pos', v),
                 size=lambda w, v: setattr(sep.canvas.before.children[-1], 'size', v))
        right_panel.add_widget(sep)

        self.scroll = ScrollView(size_hint_y=0.92, bar_color=COLOR_ACCENT,
                                 bar_width=6, scroll_type=['content', 'bars'])
        self.log_label = TerminalLog()
        self.scroll.add_widget(self.log_label)
        right_panel.add_widget(self.scroll)

        footer = BoxLayout(orientation='horizontal', size_hint_y=None, height=26, padding=[10, 0])
        with footer.canvas.before:
            Color(0x16/255, 0x1c/255, 0x22/255, 1)
            f_rect = Rectangle(pos=footer.pos, size=footer.size)
        footer.bind(pos=lambda w, v: setattr(f_rect, 'pos', v),
                    size=lambda w, v: setattr(f_rect, 'size', v))
        prompt_sym = Label(text=f"[color={COLOR_GREEN_HEX}]lemed@creator[/color][color={COLOR_TEXT_DIM_HEX}]:[/color][color={COLOR_ACCENT_HEX}]~$[/color]",
                           markup=True, font_name=FONT_MONO, font_size='11sp',
                           size_hint_x=None, width=180)
        self.cmd_input = TextInput(text="", multiline=False,
                                   font_name=FONT_MONO, font_size='11sp',
                                   background_color=(0,0,0,0), foreground_color=COLOR_TEXT,
                                   cursor_color=COLOR_GREEN, padding=[4, 4],
                                   size_hint_x=0.8, write_tab=False)
        self._style_input(self.cmd_input, transparent=True)
        self.cmd_input.bind(on_text_validate=self.on_cmd_enter)
        footer.add_widget(prompt_sym)
        footer.add_widget(self.cmd_input)
        right_panel.add_widget(footer)

        root.add_widget(right_panel)

        self._print_banner()
        return root

    # ---------- helpers UI ----------
    def _style_input(self, ti, transparent=False):
        ti.background_normal = ''
        ti.background_active = ''
        if transparent:
            ti.background_color = (0,0,0,0)
        else:
            ti.background_color = COLOR_INPUT_BG

    def _field_label(self, text):
        lbl = Label(text=text, color=COLOR_TEXT_DIM, font_name=FONT_MONO,
                    font_size='9sp', bold=True, halign='left',
                    size_hint_y=None, height=16)
        lbl.bind(size=lambda w, v: setattr(w, 'text_size', (v[0], None)))
        return lbl

    def _divider(self):
        d = Widget(size_hint_y=None, height=1)
        with d.canvas.before:
            Color(*COLOR_BORDER)
            Rectangle(pos=d.pos, size=d.size)
        d.bind(pos=lambda w, v: setattr(d.canvas.before.children[-1], 'pos', v),
               size=lambda w, v: setattr(d.canvas.before.children[-1], 'size', v))
        return d

    def _print_banner(self):
        # ASCII Art LEMED CREATOR dengan karakter standar agar pasti muncul
        art = (
            "██╗     ███████╗███╗   ███╗███████╗██████╗   \n"  
            "██║     ██╔════╝████╗ ████║██╔════╝██╔══██╗ \n"   
            "██║     █████╗  ██╔████╔██║█████╗  ██║  ██║ \n"   
            "██║     ██╔══╝  ██║╚██╔╝██║██╔══╝  ██║  ██║  \n"  
            "███████╗███████╗██║ ╚═╝ ██║███████╗██████╔╝  \n"  
            "╚══════╝╚══════╝╚═╝     ╚═╝╚══════╝╚═════╝     \n"
                                               
        )
        banner = (
            f"[color={COLOR_GREEN_HEX}]{art}[/color]\n"
            f"[color={COLOR_TEXT_DIM_HEX}]───────────────────────────────────────────────────────────[/color]\n"
            f"[color={COLOR_TEXT_HEX}]  LEMED CREATOR IDE  ·  v1.0[/color]\n"
            f"[color={COLOR_TEXT_DIM_HEX}]  Author  :[/color] [color={COLOR_YELLOW_HEX}]Daniel Kristian[/color]\n"
            f"[color={COLOR_TEXT_DIM_HEX}]  Class   :[/color] [color={COLOR_YELLOW_HEX}]XII TKJ 2[/color]\n"
            f"[color={COLOR_TEXT_DIM_HEX}]  Engine  :[/color] [color={COLOR_ACCENT_HEX}]OpenRouter GPT-4o-mini[/color]\n"
            f"[color={COLOR_TEXT_DIM_HEX}]───────────────────────────────────────────────────────────[/color]\n"
            f"[color=2ea04f]✔[/color] [color={COLOR_TEXT_HEX}]System initialized.[/color]\n"
            f"[color=2ea04f]✔[/color] [color={COLOR_TEXT_HEX}]Memory module loaded.[/color]\n"
            f"[color=2ea04f]✔[/color] [color={COLOR_TEXT_HEX}]Tool registry ready:[/color] [color={COLOR_PURPLE_HEX}]list_files, read_file, write_file, browse_web, save_to_memory, read_memory[/color]\n"
            f"[color={COLOR_TEXT_DIM_HEX}]─' ~/agent/logs $[/color] [color={COLOR_GREEN_HEX}]awaiting input...[/color]\n"
        )
        self.log_label.text = banner

    # ---------- file chooser ----------
    def show_filechooser(self, instance):
        content = BoxLayout(orientation='vertical')
        filechooser = FileChooserIconView(dirselect=True)
        btn_select = Button(text="Pilih Folder", size_hint_y=0.12,
                            font_name=FONT_MONO, background_color=COLOR_BTN_RUN)
        def select_folder(inst):
            if filechooser.selection:
                self.folder_path.text = filechooser.selection[0]
            popup.dismiss()
        btn_select.bind(on_press=select_folder)
        content.add_widget(filechooser)
        content.add_widget(btn_select)
        popup = Popup(title="Pilih Folder Project", content=content,
                      size_hint=(0.9, 0.9), title_color=COLOR_ACCENT)
        popup.open()

    # ---------- logging berwarna ----------
    def log(self, message, color=None):
        Clock.schedule_once(lambda dt: self._append_log(message, color))

    def _append_log(self, message, color=None):
        col = color if color else COLOR_TEXT_HEX
        line = f"[color={col}]{message}[/color]\n"
        self.log_label.text += line
        Clock.schedule_once(self._scroll_bottom, 0.05)

    def _scroll_bottom(self, *_):
        self.scroll.scroll_y = 0

    def clear_log(self, *_):
        self._print_banner()

    def set_status(self, text, color_tag="2ea04f"):
        self.status_label.text = f"[color={COLOR_TEXT_DIM_HEX}]● STATUS: [color={color_tag}]{text}[/color][/color]"

    def on_cmd_enter(self, instance):
        cmd = instance.text.strip()
        instance.text = ""
        if not cmd:
            return
        self.log(f"$ {cmd}", COLOR_GREEN_HEX)
        if cmd.lower() in ("clear", "cls"):
            self.clear_log()
        elif cmd.lower() in ("help", "?"):
            self.log("Available: clear | help | memory | status", COLOR_TEXT_DIM_HEX)
        elif cmd.lower() == "memory":
            mem = load_memory()
            self.log(json.dumps(mem, indent=2), COLOR_PURPLE_HEX)
        elif cmd.lower() == "status":
            self.log(f"running={self.running}", COLOR_YELLOW_HEX)
        else:
            self.log("Unknown command. Try: help", COLOR_RED_HEX)

    # ---------- agent ----------
    def start_agent_thread(self, instance):
        if self.running:
            self.log("⚠ OpenClaw masih berjalan. Tunggu hingga selesai.", COLOR_RED_HEX)
            return
        folder = self.folder_path.text.strip()
        task = self.task_input.text.strip()
        api_key = self.api_key_input.text.strip()
        model = self.model_input.text.strip()

        if not folder:
            self.log("⚠ Harap pilih folder workspace terlebih dahulu!", COLOR_RED_HEX)
            return
        if not task:
            self.log("⚠ Harap masukkan instruksi prompt!", COLOR_RED_HEX)
            return

        global OPENROUTER_API_KEY, DEFAULT_MODEL
        OPENROUTER_API_KEY = api_key
        DEFAULT_MODEL = model

        self.running = True
        self.set_status("RUNNING", COLOR_YELLOW_HEX)
        self.log_label.text += "\n"
        threading.Thread(target=self.run_agent_wrapper, args=(task, folder), daemon=True).start()

    def run_agent_wrapper(self, task, folder):
        try:
            self.run_agent(task, folder)
        except Exception as e:
            self.log("❌❌ FATAL ERROR ❌❌", COLOR_RED_HEX)
            self.log(str(e), COLOR_RED_HEX)
            self.log(traceback.format_exc(), COLOR_RED_HEX)
        finally:
            self.running = False
            Clock.schedule_once(lambda dt: self.set_status("IDLE", COLOR_YELLOW_HEX))

    def run_agent(self, task, folder):
        mem_data = load_memory()
        mem_str = json.dumps(mem_data) if (mem_data.get("facts") or mem_data.get("tasks")) else "No past memories."
        messages = [
            {"role": "system", "content": PERSONA_PROMPT + f"\nCurrent Project Folder: {folder}\nPast Memories: {mem_str}"},
            {"role": "user", "content": task}
        ]
        headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}
        max_iterations = 20

        for iteration in range(1, max_iterations + 1):
            def update_iter_lbl(dt, i=iteration):
                self.iter_label.text = f"ITER {i}/{max_iterations}"
            Clock.schedule_once(update_iter_lbl)
            
            payload = {"model": DEFAULT_MODEL, "messages": messages, "tools": TOOLS, "tool_choice": "auto"}
            self.log("━" * 60, COLOR_TEXT_DIM_HEX)
            self.log(f"🧠  OpenClaw sedang berpikir...  (Iterasi {iteration}/{max_iterations})", COLOR_ACCENT_HEX)

            response = None
            try:
                response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload)
                response.raise_for_status()
                result = response.json()
            except Exception as e:
                self.log(f"❌ API Error: {str(e)}", COLOR_RED_HEX)
                if response is not None:
                    self.log(f"   Response: {response.text[:300]}", COLOR_RED_HEX)
                break

            msg = result["choices"][0]["message"]
            messages.append(msg)

            if msg.get("content"):
                self.log(f"💭 [Pikiran OpenClaw]:", COLOR_PURPLE_HEX)
                self.log(msg['content'], COLOR_TEXT_HEX)

            if msg.get("tool_calls"):
                for tool_call in msg["tool_calls"]:
                    func_name = tool_call["function"]["name"]
                    args_str = tool_call["function"]["arguments"]
                    self.log(f"🛠️  [TOOL CALL] {func_name}({args_str})", COLOR_YELLOW_HEX)
                    tool_result = execute_tool(tool_call)
                    preview = str(tool_result)[:300]
                    self.log(f"✅  [RESULT] {preview}", COLOR_GREEN_HEX)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "name": func_name,
                        "content": str(tool_result)
                    })
            else:
                self.log("✅  [STATUS] Tugas selesai!", COLOR_GREEN_HEX)
                break
        else:
            self.log("⚠  Batas iterasi (20x) tercapai.", COLOR_YELLOW_HEX)


if __name__ == "__main__":
    OpenClawApp().run()