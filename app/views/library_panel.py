import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import ttk
from typing import Callable

from ..controllers.metadata_controller import MetadataController
from ..models import FilterMode
from ..ui.components.library_table import LibraryTable
from ..ui.tokens import SPACING
from .library_chrome import LibraryChrome


@dataclass
class LibraryPanelBundle:
    frame: ttk.LabelFrame
    tree: LibraryTable
    select_button: ttk.Button
    search_label: ttk.Label
    filter_label: ttk.Label
    sort_menu: ttk.Combobox
    sort_var: tk.StringVar
    search_var: tk.StringVar
    search_entry: ttk.Entry
    filter_var: tk.StringVar
    filter_menu: ttk.Combobox
    result_label: ttk.Label
    action_button: ttk.Button
    clear_button: ttk.Button
    refresh_button: ttk.Button
    delete_button: ttk.Button
    empty_state_frame: tk.Frame
    empty_state_label: tk.Label
    empty_state_button: ttk.Button
    extra_button: ttk.Button | None = None
    second_extra_button: ttk.Button | None = None
    transfer_button: ttk.Button | None = None
    youtube_download_button: ttk.Button | None = None
    chrome: LibraryChrome | None = None

    def panel_state(self, controller: MetadataController) -> dict[str, object]:
        return {
            "controller": controller,
            "chrome": self.chrome,
            "tree": self.tree,
            "search_var": self.search_var,
            "search_entry": self.search_entry,
            "search_placeholder_active": False,
            "filter_var": self.filter_var,
            "filter_mode": FilterMode.ALL,
            "filter_menu": self.filter_menu,
            "result_label": self.result_label,
            "refresh_after_id": None,
            "empty_state_frame": self.empty_state_frame,
            "empty_state_label": self.empty_state_label,
            "empty_state_button": self.empty_state_button,
        }


def build_library_panel(
    parent,
    *,
    controller: MetadataController,
    title: str,
    is_main: bool,
    t: Callable[..., str],
    style_manager,
    sort_options: list[str],
    filter_options: list[str],
    on_select_folder: Callable[[MetadataController, LibraryTable], None],
    on_song_select: Callable[[MetadataController, LibraryTable], None],
    on_play_selected: Callable[[MetadataController, LibraryTable], None],
    on_start_reorder,
    on_finish_reorder,
    on_context_menu,
    on_sort: Callable[[MetadataController, LibraryTable, str], None],
    on_refresh: Callable[[MetadataController, LibraryTable], None],
    on_action: Callable[[MetadataController, LibraryTable], None],
    on_clear_folder: Callable[[MetadataController, LibraryTable], None],
    on_refresh_folder: Callable[[MetadataController, LibraryTable], None],
    on_delete_selected: Callable[[MetadataController, LibraryTable], None],
    extra_action_text: str = "",
    on_extra_action: Callable[[], None] | None = None,
    second_extra_action_text: str = "",
    on_second_extra_action: Callable[[], None] | None = None,
    on_move_to_incoming: Callable[[], None] | None = None,
    download_action_text: str = "",
    on_download_action: Callable[[], None] | None = None,
) -> LibraryPanelBundle:
    style = ttk.Style(parent)
    for name in ("Library.Secondary.TButton", "Library.Accent.TButton"):
        style.configure(name, padding=(SPACING[1], SPACING[0]))
    frame = ttk.LabelFrame(parent, text=title)
    try:
        parent.add(frame, weight=3 if is_main else 2)
    except tk.TclError:
        parent.add(frame)

    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(5, weight=1)

    toolbar = ttk.Frame(frame)
    toolbar.grid(row=0, column=0, sticky="ew", pady=(0, SPACING[0]))

    sort_var = tk.StringVar(value=t("sort.by_track_number"))
    search_var = tk.StringVar(value="")
    filter_var = tk.StringVar(value=t("filter.all"))

    select_button = ttk.Button(
        toolbar,
        text=t("button.select_folder"),
        command=lambda: on_select_folder(controller, tree),
        style="Library.Secondary.TButton",
    )
    select_button.configure(width=22)
    select_button.pack(side="left", padx=(0, SPACING[0]))

    clear_button = ttk.Button(
        toolbar,
        text=t("button.close_folder"),
        command=lambda: on_clear_folder(controller, tree),
        style="Library.Secondary.TButton",
    )
    clear_button.pack(side="left", padx=(0, 5))

    refresh_button = ttk.Button(
        toolbar,
        text="↻",
        command=lambda: on_refresh_folder(controller, tree),
        width=3,
        style="Library.Secondary.TButton",
    )
    refresh_button.pack(side="left", padx=(0, 5))

    delete_button = ttk.Button(
        toolbar,
        text="🗑",
        command=lambda: on_delete_selected(controller, tree),
        width=3,
        style="Library.Secondary.TButton",
    )
    delete_button.pack(side="left", padx=(0, 5))

    tools_row = ttk.Frame(frame)
    tools_row.grid(row=4, column=0, sticky="ew", pady=(0, SPACING[0]))
    extra_button = None
    if extra_action_text and on_extra_action is not None:
        extra_button = ttk.Button(
            tools_row,
            text=extra_action_text,
            command=on_extra_action,
            style="Library.Secondary.TButton",
        )
        extra_button.pack(side="left", padx=(0, 5))

    second_extra_button = None
    if second_extra_action_text and on_second_extra_action is not None:
        second_extra_button = ttk.Button(
            tools_row,
            text=second_extra_action_text,
            command=on_second_extra_action,
            style="Library.Secondary.TButton",
        )
        second_extra_button.pack(side="left", padx=(0, 5))

    search_row = ttk.Frame(frame)
    search_row.grid(row=1, column=0, sticky="ew", pady=(0, SPACING[0]))
    sort_menu = ttk.Combobox(
        search_row,
        textvariable=sort_var,
        values=sort_options,
        state="readonly",
        width=18,
    )
    sort_menu.pack(side="right", ipady=1)

    search_label = ttk.Label(search_row, text=t("search.label"))
    search_label.pack(side="left", padx=(0, 4))

    search_entry = ttk.Entry(search_row, textvariable=search_var)
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=1)

    filter_label = ttk.Label(search_row, text=t("filter.label"))
    # The advanced selector retains every legacy filter.

    filter_menu = ttk.Combobox(
        search_row,
        textvariable=filter_var,
        values=filter_options,
        state="readonly",
        width=16,
    )
    filter_menu.pack(side="left", ipady=1)

    result_label = ttk.Label(toolbar, text=t("filter.results", shown=0, total=0), width=12, anchor="e")
    result_label.pack(side="right", padx=(6, 0))

    scrollbar_frame = ttk.Frame(frame)
    scrollbar_frame.grid(row=5, column=0, sticky="nsew")
    scrollbar_frame.columnconfigure(0, weight=1)
    scrollbar_frame.rowconfigure(0, weight=1)

    colors = style_manager.get_theme_colors()
    tree = LibraryTable(scrollbar_frame, checkboxes=not is_main, height=13)
    tree.grid(row=0, column=0, sticky="nsew")
    for name, key in (
        ("num", "library.column_number"),
        ("title", "preview.title_field"),
        ("artist", "preview.artist"),
        ("status", "library.column_status"),
    ):
        tree.heading(name, text=t(key))

    for column, key in (("num", "sort.by_track_number"), ("title", "sort.by_title"), ("artist", "sort.by_artist")):
        tree.heading(column, command=lambda key=key: on_sort(controller, tree, t(key)))

    scrollbar = ttk.Scrollbar(scrollbar_frame, orient="vertical", command=tree.yview)
    horizontal_scrollbar = ttk.Scrollbar(scrollbar_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=scrollbar.set, xscrollcommand=horizontal_scrollbar.set)
    scrollbar.grid(row=0, column=1, sticky="ns")
    horizontal_scrollbar.grid(row=1, column=0, sticky="ew")

    empty_state_frame = tk.Frame(scrollbar_frame, background=colors["surface"], borderwidth=0)
    empty_state_frame.grid(row=0, column=0, sticky="nsew")
    empty_state_frame.columnconfigure(0, weight=1)
    empty_state_frame.rowconfigure(0, weight=1)

    empty_content = tk.Frame(empty_state_frame, background=colors["surface"], borderwidth=0)
    empty_content.grid(row=0, column=0, padx=18, pady=18)

    logo_path = Path(__file__).resolve().parents[2] / "assets" / "logo.png"
    empty_state_image = None
    if logo_path.exists():
        try:
            empty_state_image = tk.PhotoImage(file=str(logo_path)).subsample(6, 6)
        except tk.TclError:
            empty_state_image = None

    if empty_state_image is not None:
        logo_label = tk.Label(empty_content, image=empty_state_image, background=colors["surface"])
        logo_label.image = empty_state_image
        logo_label.pack(pady=(0, 10))

    empty_state_label = tk.Label(
        empty_content,
        text=t("library.empty.no_folder"),
        background=colors["surface"],
        foreground=colors["text_secondary"],
        font=style_manager.base_font,
        justify="center",
        wraplength=320,
    )
    empty_state_label.pack(pady=(0, 12))

    empty_state_button = ttk.Button(
        empty_content,
        text=t("button.select_folder"),
        command=lambda: on_select_folder(controller, tree),
        style="Library.Accent.TButton",
    )
    empty_state_button.pack()
    empty_state_frame.grid_remove()

    tree.bind("<<TreeviewSelect>>", lambda _event: on_song_select(controller, tree), add="+")
    tree.bind("<Double-1>", lambda _event: on_play_selected(controller, tree))
    tree.bind("<ButtonPress-1>", lambda event: on_start_reorder(event, controller, tree), add="+")
    tree.bind("<ButtonRelease-1>", lambda event: on_finish_reorder(event, controller, tree), add="+")
    tree.bind("<Button-3>", lambda event: on_context_menu(event, controller, tree))
    sort_menu.bind("<<ComboboxSelected>>", lambda _event: on_sort(controller, tree, sort_var.get()))
    search_var.trace_add("write", lambda *_args: on_refresh(controller, tree))
    filter_menu.bind("<<ComboboxSelected>>", lambda _event: on_refresh(controller, tree))

    action_bar = ttk.Frame(frame)
    action_bar.grid(row=6, column=0, sticky="ew", pady=(SPACING[0], 0))
    action_bar.columnconfigure(0, weight=1, uniform="library_actions")
    action_button = ttk.Button(
        action_bar,
        text=t("button.add_song" if is_main else "button.move_to_main"),
        command=lambda: on_action(controller, tree),
        style="Library.Secondary.TButton" if is_main else "Accent.TButton",
    )
    action_button.grid(row=0, column=0, sticky="ew", ipady=4)
    transfer_button = None
    if is_main and on_move_to_incoming is not None:
        action_bar.columnconfigure(1, weight=1, uniform="library_actions")
        action_button.grid_configure(padx=(0, 5))
        transfer_button = ttk.Button(
            action_bar,
            text=t("button.move_to_incoming"),
            command=on_move_to_incoming,
            style="Library.Accent.TButton",
        )
        transfer_button.grid(row=0, column=1, sticky="ew", padx=(5, 0), ipady=4)

    youtube_download_button = None
    if not is_main and download_action_text and on_download_action is not None:
        youtube_download_button = ttk.Button(
            toolbar,
            text=download_action_text,
            command=on_download_action,
            style="Library.Secondary.TButton",
        )
        youtube_download_button.pack(side="right", padx=SPACING[0])

    bundle = LibraryPanelBundle(
        frame=frame,
        tree=tree,
        select_button=select_button,
        search_label=search_label,
        filter_label=filter_label,
        sort_menu=sort_menu,
        sort_var=sort_var,
        search_var=search_var,
        search_entry=search_entry,
        filter_var=filter_var,
        filter_menu=filter_menu,
        result_label=result_label,
        action_button=action_button,
        clear_button=clear_button,
        refresh_button=refresh_button,
        delete_button=delete_button,
        empty_state_frame=empty_state_frame,
        empty_state_label=empty_state_label,
        empty_state_button=empty_state_button,
        extra_button=extra_button,
        second_extra_button=second_extra_button,
        transfer_button=transfer_button,
        youtube_download_button=youtube_download_button,
    )

    bundle.chrome = LibraryChrome(bundle, controller, is_main=is_main, translator=t, on_refresh=on_refresh)
    return bundle
