import tkinter as tk
import threading
import queue
import sys

from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr

from agent.pipeline import ProjectPipeline


class QueueWriter:

    def __init__(self, event_queue, api_key=""):

        self.event_queue = event_queue
        self.api_key = api_key

    def write(self, message):

        original_length = len(message)

        if message:

            if self.api_key:

                message = message.replace(
                    self.api_key,
                    "[REDACTED]"
                )

            self.event_queue.put(
                ("log", message)
            )

        return original_length

    def flush(self):

        pass


class CodingAgentApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Architecture Code Agent"
        )

        self.root.geometry("1100x740")
        self.root.minsize(780, 560)

        # ======================================
        # APPLICATION VARIABLES
        # ======================================

        self.api_key = tk.StringVar()

        self.documentation_path = tk.StringVar()

        self.architecture_view_path = tk.StringVar()

        self.output_directory = tk.StringVar()

        self.status = tk.StringVar(
            value="Ready"
        )

        self.show_api_key = tk.BooleanVar(
            value=False
        )

        self.project_budget = 1.0

        self.budget_status = tk.StringVar(
            value="Project budget: $1.00"
        )

        # ======================================
        # BACKGROUND PROCESSING
        # ======================================

        self.event_queue = queue.Queue()

        self.worker_thread = None

        self.is_running = False

        # Initialize interface

        self.configure_styles()

        self.build_interface()

        self.log(
            "[READY] Coding agent initialized."
        )

        self.log(
            "[INFO] Select architecture documents "
            "and configure your API key."
        )

        self.log(
            "[INFO] Per-project budget tracking enabled."
        )

        self.log(
            "[INFO] Each new project has a $1.00 "
            "API budget."
        )

        # Start processing background events

        self.root.after(
            100,
            self.process_events
        )

        # Handle application closure

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )

    # ==========================================
    # GUI STYLING
    # ==========================================

    def configure_styles(self):
        self.colors = dict(bg='#0b1220', panel='#152033', field='#0e1829',
                           text='#e6edf7', muted='#a2b2ca', accent='#2563eb',
                           border='#30415b')
        c = self.colors
        self.root.configure(background=c['bg'])
        style = ttk.Style(self.root)
        style.theme_use('clam')
        style.configure('.', font=('Segoe UI', 10), background=c['panel'], foreground=c['text'])
        style.configure('TFrame', background=c['panel'])
        style.configure('Main.TFrame', background=c['bg'])
        style.configure('Title.TLabel', background=c['bg'], font=('Segoe UI', 23, 'bold'))
        style.configure('Subtitle.TLabel', background=c['bg'], foreground=c['muted'])
        style.configure('Section.TLabel', font=('Segoe UI', 12, 'bold'))
        style.configure('Muted.TLabel', foreground=c['muted'])
        style.configure('Status.TLabel', foreground='#93c5fd', font=('Segoe UI', 10, 'bold'))
        style.configure('TEntry', fieldbackground=c['field'], foreground=c['text'],
                        insertcolor=c['text'], bordercolor=c['border'], padding=4)
        style.configure('TButton', background='#263750', foreground=c['text'],
                        bordercolor=c['border'], padding=(10, 4))
        style.map('TButton', background=[('active', '#354b69'), ('disabled', '#263044')],
                  foreground=[('disabled', '#8290a6')])
        style.configure('Generate.TButton', background=c['accent'], foreground='white',
                        font=('Segoe UI', 12, 'bold'), padding=7, bordercolor=c['accent'])
        style.map('Generate.TButton', background=[('disabled', '#263044'), ('active', '#3b82f6')])
        style.configure('TCheckbutton', indicatorbackground=c['field'])
        style.map('TCheckbutton', background=[('active', c['panel'])],
                  indicatorbackground=[('selected', c['accent'])])
        style.configure('Horizontal.TProgressbar', background='#60a5fa',
                        troughcolor=c['field'], bordercolor=c['field'], thickness=6)
        style.configure('Vertical.TScrollbar', background='#354761', troughcolor=c['field'],
                        bordercolor=c['field'], arrowcolor=c['text'])

    def build_interface(self):
        c = self.colors
        main = ttk.Frame(self.root, style='Main.TFrame', padding=12)
        main.pack(fill='both', expand=True)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)
        header = ttk.Frame(main, style='Main.TFrame')
        header.grid(row=0, column=0, sticky='ew', pady=(0, 8))
        ttk.Label(header, text='Architecture Code Agent', style='Title.TLabel').pack(anchor='w')
        ttk.Label(header, text='Architecture to source code  /  DeepSeek V4 Pro',
                  style='Subtitle.TLabel').pack(anchor='w')
        body = ttk.Frame(main, style='Main.TFrame')
        body.grid(row=1, column=0, sticky='nsew')
        body.columnconfigure(0, weight=1, uniform='pane')
        body.columnconfigure(1, weight=1, uniform='pane')
        body.rowconfigure(0, weight=1)
        # Scrollable configuration keeps every field accessible at small heights.
        left = ttk.Frame(body)
        left.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        self.config_panel = left
        self.loading_panel = ttk.Frame(body, padding=24)
        center = ttk.Frame(self.loading_panel)
        center.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.85)
        ttk.Label(center, text='Generating your project', style='Section.TLabel').pack(pady=(0, 12))
        self.loading_animation = ttk.Progressbar(center, mode='indeterminate', length=220)
        self.loading_animation.pack(fill='x', pady=12)
        ttk.Label(center, text='Planning, writing code and running checks.\nConfiguration is locked until generation finishes.', style='Muted.TLabel', justify='center', wraplength=260).pack(pady=12)
        canvas = tk.Canvas(left, bg=c['panel'], highlightthickness=0, width=1, height=1)
        scroll = ttk.Scrollbar(left, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        config = ttk.Frame(canvas, padding=10)
        window = canvas.create_window((0, 0), window=config, anchor='nw')
        config.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>', lambda e: canvas.itemconfigure(window, width=e.width))

        def section(title, subtitle):
            frame = ttk.Frame(config)
            frame.pack(fill='x', pady=(0, 8))
            ttk.Label(frame, text=title, style='Section.TLabel').pack(anchor='w')
            if subtitle:
                ttk.Label(frame, text=subtitle, style='Muted.TLabel').pack(anchor='w', pady=(0, 3))
            return frame

        model = section('01  Model configuration', 'DeepSeek V4 Pro  /  Official API')
        ttk.Label(model, text='API key').pack(anchor='w')
        keyrow = ttk.Frame(model)
        keyrow.pack(fill='x', pady=(4, 0))
        self.api_entry = ttk.Entry(keyrow, textvariable=self.api_key, show='*', width=12)
        self.api_entry.pack(side='left', fill='x', expand=True)
        ttk.Checkbutton(keyrow, text='Show', variable=self.show_api_key,
                        command=self.toggle_api_key).pack(side='right', padx=(8, 0))
        docs = section('02  Architecture documents', '')
        def selector(parent, label, variable, command):
            ttk.Label(parent, text=label).pack(anchor='w', pady=(4, 2))
            row = ttk.Frame(parent)
            row.pack(fill='x')
            ttk.Entry(row, textvariable=variable, width=12).pack(side='left', fill='x', expand=True)
            ttk.Button(row, text='Browse', command=command).pack(side='right', padx=(6, 0))
        selector(docs, 'Documentation', self.documentation_path, lambda: self.select_file(self.documentation_path))
        selector(docs, 'Architecture view', self.architecture_view_path, lambda: self.select_file(self.architecture_view_path))
        task = section('03  Implementation task', '')
        self.task_input = ScrolledText(task, height=4, width=20, wrap='word',
                                      bg=c['field'], fg=c['text'], insertbackground=c['text'],
                                      relief='flat', padx=6, pady=4, font=('Segoe UI', 10))
        self.task_input.pack(fill='x')
        self.task_input.insert('1.0', 'Implement the supplied software architecture as a functional application using the documented technology stack and application type. Include source code, dependency information, README documentation and automated tests. Document architectural adaptations and limitations.')
        output = section('04  Output directory', '')
        output_row = ttk.Frame(output)
        output_row.pack(fill='x')
        ttk.Entry(output_row, textvariable=self.output_directory, width=12).pack(side='left', fill='x', expand=True)
        ttk.Button(output_row, text='Browse', command=self.select_output_directory).pack(side='right', padx=(6, 0))
        right = ttk.Frame(body, padding=10)
        right.grid(row=0, column=1, sticky='nsew', padx=(8, 0))
        ttk.Label(right, text='Execution console', style='Section.TLabel').pack(anchor='w')
        ttk.Label(right, text='Live planning, generation and verification logs',
                  style='Muted.TLabel').pack(anchor='w', pady=(2, 6))
        self.log_output = ScrolledText(right, height=4, width=20, wrap='word',
                                      background='#080f1c', foreground='#b8d5ee',
                                      insertbackground=c['text'], font=('Consolas', 10),
                                      relief='flat', padx=10, pady=10, state='disabled')
        self.log_output.pack(fill='both', expand=True)
        footer = ttk.Frame(main, padding=8)
        footer.grid(row=2, column=0, sticky='ew', pady=(8, 0))
        info = ttk.Frame(footer)
        info.pack(fill='x')
        ttk.Label(info, textvariable=self.budget_status).pack(side='left')
        ttk.Label(info, textvariable=self.status, style='Status.TLabel').pack(side='right')
        self.progress = ttk.Progressbar(footer, mode='indeterminate')
        self.progress.pack(fill='x', pady=(4, 4))
        self.generate_button = ttk.Button(footer, text='Generate Project',
                                          style='Generate.TButton', command=self.start_generation)
        self.generate_button.pack(fill='x')

    def create_file_selector(
        self,
        parent,
        row,
        label,
        variable
    ):

        ttk.Label(
            parent,
            text=label
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        ttk.Entry(
            parent,
            textvariable=variable
        ).grid(
            row=row,
            column=1,
            sticky="ew",
            padx=5
        )

        ttk.Button(
            parent,
            text="Browse",
            command=lambda: self.select_file(
                variable
            )
        ).grid(
            row=row,
            column=2,
            padx=5
        )

    # ==========================================
    # API KEY VISIBILITY
    # ==========================================

    def toggle_api_key(self):

        self.api_entry.configure(
            show=(
                ""
                if self.show_api_key.get()
                else "*"
            )
        )

    # ==========================================
    # SELECT ARCHITECTURE DOCUMENT
    # ==========================================

    def select_file(self, variable):

        if self.is_running:
            return

        filename = filedialog.askopenfilename(
            parent=self.root,
            title="Select Architecture Document",
            filetypes=[
                ("Markdown files", "*.md"),
                ("Text files", "*.txt")
            ]
        )

        if filename:

            variable.set(filename)

            self.log(
                f"[INFO] Selected: "
                f"{Path(filename).name}"
            )

    # ==========================================
    # SELECT OUTPUT DIRECTORY
    # ==========================================

    def select_output_directory(self):

        if self.is_running:
            return

        directory = filedialog.askdirectory(
            parent=self.root,
            title="Select Output Directory"
        )

        if directory:

            self.output_directory.set(
                directory
            )

            self.log(
                f"[INFO] Output directory: "
                f"{directory}"
            )

    # ==========================================
    # EXECUTION LOGGING
    # ==========================================

    def log(self, message):

        self.log_output.configure(
            state="normal"
        )

        self.log_output.insert(
            "end",
            message + "\n"
        )

        self.log_output.see("end")

        self.log_output.configure(
            state="disabled"
        )

    # ==========================================
    # INPUT VALIDATION
    # ==========================================

    def validate_inputs(self):

        if not self.api_key.get().strip():

            raise ValueError(
                "Please enter your DeepSeek API key."
            )

        documents = [
            self.documentation_path.get().strip(),
            self.architecture_view_path.get().strip()
        ]

        for filename in documents:

            if not filename:

                raise ValueError(
                    "Please select both "
                    "architecture documents."
                )

            path = Path(filename)

            if not path.is_file():

                raise ValueError(
                    f"Document not found: {filename}"
                )

            if path.suffix.lower() not in {
                ".md", ".txt"
            }:

                raise ValueError(
                    "Only Markdown and text "
                    "documents are supported."
                )

        if (
            Path(documents[0]).resolve()
            == Path(documents[1]).resolve()
        ):

            raise ValueError(
                "Please select two different documents."
            )

        task = self.task_input.get(
            "1.0",
            "end"
        ).strip()

        if not task:

            raise ValueError(
                "Please enter an implementation task."
            )

        output = self.output_directory.get().strip()

        if not output:

            raise ValueError(
                "Please select an output directory."
            )

        output_path = Path(output).resolve()

        if output_path.exists():

            if not output_path.is_dir():

                raise ValueError(
                    "Output path must be a directory."
                )

            if any(output_path.iterdir()):

                raise ValueError(
                    "Output directory must be empty. "
                    "Please select a new empty folder."
                )

        return {
            "api_key": self.api_key.get().strip(),

            "document_paths": [
                str(Path(filename).resolve())
                for filename in documents
            ],

            "user_task": task,

            "output_directory": str(output_path),

            "budget": self.project_budget
        }

    # ==========================================
    # START PROJECT GENERATION
    # ==========================================

    def start_generation(self):

        if self.is_running:

            return

        try:

            settings = self.validate_inputs()

        except (ValueError, OSError) as error:

            self.status.set(
                "Invalid input"
            )

            self.log(
                f"[ERROR] {error}"
            )

            messagebox.showerror(
                "Input Error",
                str(error),
                parent=self.root
            )

            return

        # Consent is requested for every generation, never persisted.
        settings["allow_windows_execution"] = False
        if sys.platform == "win32":
            confirmed = messagebox.askyesno(
                "Allow unsandboxed Windows execution?",
                "Generated code and tests will run with your Windows "
                "user permissions. They may access files and the network. "
                "Environment filtering is not a security sandbox.\n\n"
                "Use a disposable VM or isolated test account without personal "
                "files or secrets. Do not run as administrator.\n\n"
                "Allow execution for this project?",
                default="no", parent=self.root
            )
            if not confirmed:
                return
            settings["allow_windows_execution"] = True
        elif not sys.platform.startswith("linux"):
            messagebox.showerror("Unsupported platform", "Use Linux or Windows.", parent=self.root)
            return

        confirmed = messagebox.askyesno(
            "Confirm Project Generation",
            f"Project budget: ${settings['budget']:.2f}\n\n"
            "This task consumes DeepSeek API credits and executes generated code.\n"
            "Linux uses Bubblewrap; Windows execution is unsandboxed.\n\n"
            "Continue?",
            default="no", parent=self.root
        )
        if not confirmed:
            return

        settings["allow_dependency_installation"] = messagebox.askyesno(
            "Allow npm dependency installation?",
            "Download registry packages for this project? Lifecycle scripts are disabled, "
            "but installation is not sandboxed and packages may be unsafe. "
            "Use an isolated test account or VM. Declining skips installation.",
            default="no", parent=self.root
        )

        # Update application state

        self.is_running = True

        self.generate_button.configure(
            state="disabled"
        )

        self.status.set(
            "Generating project..."
        )

        self.budget_status.set(
            "Spent: $0.0000 | "
            f"Remaining: ${settings['budget']:.4f}"
        )

        self.progress.start(10)
        self.set_configuration_busy(True)

        self.log(
            "\n========== GENERATION STARTED =========="
        )

        self.log(
            "[INFO] Initializing project pipeline."
        )

        self.log(
            f"[INFO] Project budget: "
            f"${settings['budget']:.2f}"
        )

        self.log(
            "[INFO] Planning and code generation "
            "will share the same project budget."
        )

        # Execute pipeline in a background thread

        self.worker_thread = threading.Thread(
            target=self.run_pipeline,
            args=(settings,),
            daemon=False
        )

        try:

            self.worker_thread.start()

        except RuntimeError as error:

            self.reset_generation_state()

            self.status.set(
                "Generation failed"
            )

            self.log(
                f"[ERROR] {error}"
            )

            messagebox.showerror(
                "Worker Error",
                str(error),
                parent=self.root
            )

    # ==========================================
    # BACKGROUND PIPELINE WORKER
    # ==========================================

    def run_pipeline(self, settings):

        writer = QueueWriter(
            self.event_queue,
            api_key=settings["api_key"]
        )

        try:

            with redirect_stdout(writer):

                with redirect_stderr(writer):

                    # A fresh budget is created
                    # for each new project.
                    #
                    # ProjectPipeline automatically
                    # stores the ledger inside:
                    # reports/budget_ledger.json

                    pipeline = ProjectPipeline(
                        output_directory=(
                            settings["output_directory"]
                        ),

                        api_key=settings["api_key"],

                        budget=settings["budget"],

                        initial_cost=0.0,
                        allow_windows_execution=settings.get("allow_windows_execution") is True,
                        allow_dependency_installation=settings.get("allow_dependency_installation") is True
                    )

                    result = pipeline.run(
                        document_paths=(
                            settings["document_paths"]
                        ),

                        user_task=(
                            settings["user_task"]
                        ),

                        max_agent_steps=90
                    )

            # Redact API key from displayed errors

            if isinstance(result.get("error"), str):

                result["error"] = (
                    result["error"].replace(
                        settings["api_key"],
                        "[REDACTED]"
                    )
                )

            self.event_queue.put(
                ("result", result)
            )

        except Exception as error:

            message = (
                f"{type(error).__name__}: {error}"
            )

            message = message.replace(
                settings["api_key"],
                "[REDACTED]"
            )

            self.event_queue.put(
                ("error", message)
            )

    # ==========================================
    # BACKGROUND EVENT PROCESSING
    # ==========================================

    def process_events(self):

        try:

            # Limit events processed per cycle
            # to keep the GUI responsive.

            for _ in range(200):

                event_type, data = (
                    self.event_queue.get_nowait()
                )

                if event_type == "log":

                    self.log_output.configure(
                        state="normal"
                    )

                    self.log_output.insert(
                        "end",
                        data
                    )

                    self.log_output.see("end")

                    self.log_output.configure(
                        state="disabled"
                    )

                elif event_type == "result":

                    self.finish_generation(
                        data
                    )

                elif event_type == "error":

                    self.reset_generation_state()

                    self.status.set(
                        "Generation failed"
                    )

                    self.budget_status.set(
                        "Check project budget ledger"
                    )

                    self.log(
                        f"[ERROR] {data}"
                    )

                    messagebox.showerror(
                        "Generation Error",
                        data,
                        parent=self.root
                    )

        except queue.Empty:

            pass

        finally:

            self.root.after(
                100,
                self.process_events
            )

    # ==========================================
    # RESET APPLICATION STATE
    # ==========================================

    def set_configuration_busy(self, busy):
        # Keep compatibility with headless test fixtures.
        if not hasattr(self, "config_panel"):
            return
        def lock_widgets(parent):
            for widget in parent.winfo_children():
                if isinstance(widget, (ttk.Entry, ttk.Button, ttk.Checkbutton)):
                    widget.state(["disabled"] if busy else ["!disabled"])
                elif isinstance(widget, tk.Text):
                    widget.configure(state="disabled" if busy else "normal")
                lock_widgets(widget)
        lock_widgets(self.config_panel)
        if busy:
            self.show_api_key.set(False)
            self.toggle_api_key()
            self.root.focus_set()
            self.config_panel.grid_remove()
            self.loading_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
            self.loading_animation.start(15)
        else:
            self.loading_animation.stop()
            self.loading_panel.grid_remove()
            self.config_panel.grid()

    def reset_generation_state(self):

        self.is_running = False

        self.progress.stop()
        self.set_configuration_busy(False)

        self.generate_button.configure(
            state="normal"
        )

    # ==========================================
    # DISPLAY GENERATION RESULTS
    # ==========================================

    def finish_generation(self, result):

        self.reset_generation_state()

        budget = result.get(
            "budget",
            {}
        )

        spent = budget.get(
            "estimated_cost_usd"
        )

        remaining = budget.get(
            "remaining_budget_usd"
        )

        requests = budget.get(
            "requests",
            0
        )

        total_tokens = budget.get(
            "total_tokens",
            0
        )

        if spent is not None and remaining is not None:

            self.budget_status.set(
                f"Spent: ${spent:.4f} | "
                f"Remaining: ${remaining:.4f}"
            )

            cost_text = f"${spent:.6f}"

        else:

            self.budget_status.set(
                "Budget information unavailable"
            )

            cost_text = "Unavailable"

        self.log(
            "\n========== GENERATION RESULT =========="
        )

        self.log(
            f"Status: {result.get('status')}"
        )

        self.log(
            f"Estimated project cost: {cost_text}"
        )

        if remaining is not None:

            self.log(
                f"Remaining budget: ${remaining:.6f}"
            )

        self.log(
            f"Total API requests: {requests}"
        )

        self.log(
            f"Total tokens consumed: {total_tokens}"
        )

        self.log(
            "Project directory: "
            + result.get(
                "project_directory",
                ""
            )
        )

        self.log(
            "Reports directory: "
            + result.get(
                "reports_directory",
                ""
            )
        )

        ledger_path = budget.get(
            "ledger_path"
        )

        if ledger_path:

            self.log(
                f"Budget ledger: {ledger_path}"
            )

        # ======================================
        # SUCCESSFUL GENERATION
        # ======================================

        if result.get("success"):

            verification = result.get(
                "verification",
                {}
            )

            warnings = verification.get(
                "warning_count",
                0
            )

            self.log(
                f"Verification warnings: {warnings}"
            )

            if warnings:

                self.status.set(
                    "Completed with warnings"
                )

            else:

                self.status.set(
                    "Verification checks passed"
                )

            # Short completion dialog to prevent
            # excessive wrapping on Ubuntu.

            messagebox.showinfo(
                "Generation Completed",

                "Automated verification checks passed.\n"
                f"Warnings: {warnings}\n"
                f"Estimated cost: {cost_text}\n\n"

                "See the execution log for output paths.\n"
                "Manual verification is still required.",

                parent=self.root
            )

        # ======================================
        # INCOMPLETE OR FAILED GENERATION
        # ======================================

        else:

            self.status.set(
                "Generation incomplete"
            )

            error = result.get("error") or (
                "One or more verification "
                "checks failed."
            )

            self.log(
                f"[ERROR] {error}"
            )

            messagebox.showwarning(
                "Generation Incomplete",

                "Project generation did not pass "
                "all verification checks.\n\n"

                "Check the execution log "
                "and generated reports.",

                parent=self.root
            )

    # ==========================================
    # APPLICATION CLOSURE
    # ==========================================

    def on_close(self):

        if self.is_running:

            messagebox.showwarning(
                "Generation in Progress",

                "Project generation is currently "
                "running.\n\n"

                "Please wait until the task finishes "
                "before closing the application.",

                parent=self.root
            )

            return

        self.root.destroy()
