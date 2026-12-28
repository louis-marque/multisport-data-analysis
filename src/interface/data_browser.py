from __future__ import annotations

import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk


SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
os.chdir(SRC_DIR)

PYTHON_ROOT = Path(sys.executable).resolve().parent
TCL_DIR = PYTHON_ROOT / "tcl" / "tcl8.6"
TK_DIR = PYTHON_ROOT / "tcl" / "tk8.6"
if TCL_DIR.exists():
    os.environ.setdefault("TCL_LIBRARY", str(TCL_DIR))
if TK_DIR.exists():
    os.environ.setdefault("TK_LIBRARY", str(TK_DIR))

from interface.data_services import (  # noqa: E402
    SPORT_CONFIGS,
    DataStore,
    basketball_team_season_stats,
    build_standings,
    coach_names,
    competitions_for_team,
    group_matches_for_navigation,
    match_sort_key,
    phase_standing_sections,
    player_names,
    should_show_selection_standings,
    teams_for_player,
    teams_from_matches,
)


COLORS = {
    "bg": "#f4f5f2",
    "panel": "#ffffff",
    "panel_alt": "#ecefea",
    "line": "#c9cfc4",
    "text": "#1d2420",
    "muted": "#68736c",
    "accent": "#1f6f5b",
    "accent_alt": "#315f99",
    "danger": "#9b3d3d",
    "select": "#dfe8e2",
}


class DataBrowser(tk.Tk):
    """Interface graphique de navigation dans les donnees sportives.

    Attributes
    ----------
    store : DataStore
        Cache et point d'acces aux competitions.
    history : list
        Pile de callbacks utilisee pour la navigation arriere.
    object_context : dict[int, dict]
        Contexte associe aux objets affiches dans les tableaux.
    """

    def __init__(self):
        """Initialise l'objet avec les valeurs fournies."""
        super().__init__()
        self.title("Explorateur de donnees sportives")
        self.geometry("1320x820")
        self.minsize(980, 620)
        self.configure(bg=COLORS["bg"])

        self.store = DataStore()
        self.history = []
        self.object_context: dict[int, dict] = {}

        self._setup_style()
        self._build_layout()
        self.show_home()

    def _setup_style(self):
        """Configure le theme ttk utilise par les tableaux."""
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=COLORS["panel"],
            foreground=COLORS["text"],
            fieldbackground=COLORS["panel"],
            rowheight=27,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=COLORS["panel_alt"],
            foreground=COLORS["text"],
            relief="flat",
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Treeview", background=[("selected", COLORS["select"])])

    def _build_layout(self):
        """Construit les conteneurs principaux de l'interface."""
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.side = tk.Frame(self, bg=COLORS["panel"], width=285)
        self.side.grid(row=0, column=0, sticky="nsew")
        self.side.grid_propagate(False)

        self.main = tk.Frame(self, bg=COLORS["bg"])
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.rowconfigure(1, weight=1)
        self.main.columnconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main()

    def _build_sidebar(self):
        """Construit la barre laterale de navigation."""
        tk.Label(
            self.side,
            text="Data Explorer",
            bg=COLORS["panel"],
            fg=COLORS["text"],
            font=("Segoe UI", 18, "bold"),
            anchor="w",
        ).pack(fill="x", padx=18, pady=(18, 8))

        self._side_button("Accueil", self.show_home, COLORS["accent"])
        self._side_button("Tout charger", self.show_all_competitions, COLORS["muted"])

        tk.Label(
            self.side,
            text="Sports",
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", padx=18, pady=(20, 6))

        for sport_label, _ in SPORT_CONFIGS:
            self._side_button(
                sport_label,
                lambda label=sport_label: self.show_sport(label),
                COLORS["text"],
            )

    def _build_main(self):
        """Construit la zone principale scrollable."""
        self.topbar = tk.Frame(self.main, bg=COLORS["bg"], height=54)
        self.topbar.grid(row=0, column=0, sticky="ew")
        self.topbar.grid_propagate(False)

        self.back_btn = tk.Button(
            self.topbar,
            text="< Retour",
            command=self.go_back,
            bg=COLORS["panel"],
            fg=COLORS["text"],
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
        )
        self.back_btn.pack(side="left", padx=16, pady=10)

        self.breadcrumb = tk.Label(
            self.topbar,
            text="",
            bg=COLORS["bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
            anchor="w",
        )
        self.breadcrumb.pack(side="left", fill="x", expand=True)

        self.canvas = tk.Canvas(self.main, bg=COLORS["bg"], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.main, orient="vertical", command=self.canvas.yview)
        self.content = tk.Frame(self.canvas, bg=COLORS["bg"])
        self.content.bind(
            "<Configure>",
            lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(self.canvas_window, width=e.width),
        )
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.scrollbar.grid(row=1, column=1, sticky="ns")

    def _on_mousewheel(self, event):
        """Fait defiler la zone principale avec la molette."""
        focus = self.focus_get()
        if isinstance(focus, ttk.Treeview):
            return
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _side_button(self, text, command, fg):
        """Cree un bouton de navigation lateral."""
        btn = tk.Button(
            self.side,
            text=text,
            command=command,
            anchor="w",
            bg=COLORS["panel"],
            fg=fg,
            activebackground=COLORS["select"],
            activeforeground=COLORS["text"],
            relief="flat",
            padx=18,
            pady=7,
            cursor="hand2",
            font=("Segoe UI", 10),
        )
        btn.pack(fill="x")
        return btn

    def _clear(self, title=""):
        """Vide la zone de contenu et met a jour le fil d'Ariane."""
        for child in self.content.winfo_children():
            child.destroy()
        self.breadcrumb.config(text=title)
        self.canvas.yview_moveto(0)

    def _push(self, callback):
        """Ajoute un callback a l'historique de navigation."""
        self.history.append(callback)

    def go_back(self):
        """Revient a la vue precedente."""
        if not self.history:
            self.show_home(push=False)
            return
        callback = self.history.pop()
        callback(push=False)

    def show_home(self, push=True):
        """Affiche la page d'accueil des sports."""
        self._clear("Accueil")
        self._title(
            "Explorateur relationnel",
            "Navigue entre sports, competitions, equipes, joueurs et matchs.",
        )

        grid = tk.Frame(self.content, bg=COLORS["bg"])
        grid.pack(fill="x", padx=24, pady=16)
        for index, (sport_label, _) in enumerate(SPORT_CONFIGS):
            card = self._card(
                grid,
                sport_label,
                "Cliquer pour charger les competitions",
                lambda label=sport_label: self.show_sport(label),
            )
            card.grid(row=index // 3, column=index % 3, sticky="nsew", padx=7, pady=7)
        for col in range(3):
            grid.columnconfigure(col, weight=1)

    def show_sport(self, sport_label: str, push=True):
        """Affiche les competitions disponibles pour un sport."""
        if push:
            self._push(self.show_home)
        self._clear(sport_label)
        self._title(sport_label, "Competitions disponibles")

        try:
            competitions = self.store.competitions_for(sport_label)
        except Exception as exc:
            self._message(f"Erreur de chargement: {exc}", danger=True)
            return

        tk.Label(
            self.content,
            text=f"{len(competitions)} competition(s) chargee(s)",
            bg=COLORS["bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(fill="x", padx=24, pady=(0, 6))

        quick = self._section(self.content, "Liste rapide")
        for comp in competitions:
            subtitle = f"{comp.date_debut} -> {comp.date_fin} | {len(comp.equipes)} equipes | {len(comp.matchs)} matchs"
            self._link_row(quick, comp.name, subtitle, lambda c=comp: self.show_competition(c))

        self._section(self.content, "Tableau detaille")
        table = self._table_frame(self.content, padx=24, pady=12)
        tree = self._tree(("name", "dates", "teams", "matches", "phases"), parent=table, height=22)
        self._tree_heading(tree, "name", "Competition", 310)
        self._tree_heading(tree, "dates", "Dates", 170)
        self._tree_heading(tree, "teams", "Equipes", 80)
        self._tree_heading(tree, "matches", "Matchs", 80)
        self._tree_heading(tree, "phases", "Phases", 80)

        for comp in competitions:
            oid = self._remember(comp, sport=sport_label)
            tree.insert(
                "",
                "end",
                iid=oid,
                values=(
                    comp.name,
                    f"{comp.date_debut} -> {comp.date_fin}",
                    len(comp.equipes),
                    len(comp.matchs),
                    len(comp.phases),
                ),
            )
        tree = self._pack_tree(table, tree)
        tree.bind("<Double-1>", lambda _e, t=tree: self._open_tree_object(t))
        self._open_selected_button(table, tree, "Ouvrir la competition selectionnee")

    def show_all_competitions(self):
        """Affiche toutes les competitions chargeables."""
        self._push(self.show_home)
        self._clear("Toutes les competitions")
        self._title("Toutes les competitions", "Chargement de tous les sports")
        try:
            competitions = self.store.load_all()
        except Exception as exc:
            self._message(f"Erreur de chargement: {exc}", danger=True)
            return
        self._competition_table(competitions)

    def show_competition(self, competition, push=True):
        """Affiche le detail d'une competition."""
        if push:
            self._push(lambda push=False: self.show_home(push=push))
        self._clear(competition.name)
        self._title(
            competition.name,
            f"{competition.sport} | {competition.date_debut} -> {competition.date_fin}",
        )

        stats = tk.Frame(self.content, bg=COLORS["bg"])
        stats.pack(fill="x", padx=24, pady=(4, 10))
        for label, value in [
            ("Equipes", len(competition.equipes)),
            ("Matchs", len(competition.matchs)),
            ("Phases", len(competition.phases)),
            ("Best of", competition.best_of),
        ]:
            self._stat(stats, label, value).pack(side="left", padx=(0, 8))

        tabs = tk.Frame(self.content, bg=COLORS["bg"])
        tabs.pack(fill="x", padx=24, pady=(8, 0))
        body = tk.Frame(self.content, bg=COLORS["bg"])
        body.pack(fill="both", expand=True, padx=24, pady=10)

        def switch(name):
            """Change la vue affichee dans le panneau courant."""
            for child in body.winfo_children():
                child.destroy()
            if name == "Phases":
                self._phase_view(body, competition)
            elif name == "Matchs":
                self._matches_view(body, sorted(competition.matchs, key=self._match_sort_key))
            elif name == "Equipes":
                self._teams_view(body, sorted(competition.equipes, key=lambda t: t.name))
            elif name == "Classement":
                self._competition_standings_view(body, competition)
            elif name == "Stats basket":
                self._basketball_competition_stats_view(body, competition)

        tab_names = ["Phases", "Matchs", "Equipes", "Classement"]
        if hasattr(competition, "classement_domicile") and hasattr(
            competition, "classement_exterieur"
        ):
            tab_names.append("Stats basket")

        for name in tab_names:
            self._tab_button(tabs, name, lambda n=name: switch(n)).pack(side="left", padx=(0, 6))
        switch("Phases")

    def _phase_view(self, parent, competition):
        """Affiche les phases rattachees a une competition."""
        for phase in competition.phases:
            phase_name = getattr(phase, "name", "Phase")
            subtitle = f"{len(phase.equipes)} equipes | {len(phase.matchs)} matchs | {phase.date_debut} -> {phase.date_fin}"
            self._link_row(
                parent, phase_name, subtitle, lambda p=phase, c=competition: self.show_phase(c, p)
            )

    def show_phase(self, competition, phase, push=True):
        """Affiche le detail d'une phase."""
        if push:
            self._push(lambda push=False, c=competition: self.show_competition(c, push=push))
        phase_name = getattr(phase, "name", "Phase")
        self._clear(phase_name)
        self._title(phase_name, f"{competition.name} | {len(phase.matchs)} matchs")

        tabs = tk.Frame(self.content, bg=COLORS["bg"])
        tabs.pack(fill="x", padx=24, pady=(8, 0))
        body = tk.Frame(self.content, bg=COLORS["bg"])
        body.pack(fill="both", expand=True, padx=24, pady=10)

        def switch(name):
            """Change la vue affichee dans le panneau courant."""
            for child in body.winfo_children():
                child.destroy()
            if name == "Journees / tours":
                self._phase_groups_view(body, competition, phase)
            elif name == "Tous les matchs":
                self._matches_view(body, sorted(phase.matchs, key=self._match_sort_key))
            elif name == "Classement":
                self._phase_standings_view(body, phase)

        for name in ("Journees / tours", "Tous les matchs", "Classement"):
            self._tab_button(tabs, name, lambda n=name: switch(n)).pack(side="left", padx=(0, 6))
        switch("Journees / tours")

    def _phase_groups_view(self, parent, competition, phase):
        """Affiche les sous-groupes ou journees d'une phase."""
        groups = self._group_matches_for_navigation(phase)
        if not groups:
            self._message("Aucun sous-groupe detecte.", parent=parent)
            return

        for label, matches in groups.items():
            teams = self._teams_from_matches(matches)
            subtitle = f"{len(matches)} matchs | {len(teams)} equipes"
            self._link_row(
                parent,
                label,
                subtitle,
                lambda group_label=label, m=matches, c=competition, p=phase: self.show_match_group(
                    c, p, group_label, m
                ),
            )

    def show_match_group(self, competition, phase, label, matches, push=True):
        """Affiche les matchs d'un sous-groupe de phase."""
        if push:
            self._push(lambda push=False, c=competition, p=phase: self.show_phase(c, p, push=push))
        self._clear(label)
        self._title(label, f"{competition.name} | {getattr(phase, 'name', 'Phase')}")

        if self._should_show_selection_standings(phase):
            frame = self._section(self.content, "Classement sur cette selection")
            self._standings_view(frame, sorted(matches, key=self._match_sort_key), phase=phase)

        frame = self._section(self.content, "Matchs")
        self._matches_view(frame, sorted(matches, key=self._match_sort_key))

    def _matches_view(self, parent, matches, compact=False):
        """Affiche une table de matchs."""
        table = self._table_frame(parent)
        tree_height = 12 if compact else 24
        tree = self._tree(
            ("date", "stage", "team_1", "score", "team_2"), parent=table, height=tree_height
        )
        self._tree_heading(tree, "date", "Date", 110)
        self._tree_heading(tree, "stage", "Phase/Journee", 180)
        self._tree_heading(tree, "team_1", "Equipe 1", 240)
        self._tree_heading(tree, "score", "Score", 80)
        self._tree_heading(tree, "team_2", "Equipe 2", 240)
        for match in matches:
            oid = self._remember(match)
            score_label = match.metadata.get("score_label")
            score_text = f"{match.score_team_1}-{match.score_team_2}"
            if score_label:
                score_text = f"{score_text} {score_label}"
            tree.insert(
                "",
                "end",
                iid=oid,
                values=(
                    match.date_match or "",
                    match.stage or match.metadata.get("round") or "",
                    match.team_1.name,
                    score_text,
                    match.team_2.name,
                ),
            )
        tree = self._pack_tree(table, tree)
        tree.bind("<Double-1>", lambda _e, t=tree: self._open_tree_object(t))
        self._open_selected_button(table, tree, "Ouvrir le match selectionne")

    def _teams_view(self, parent, teams):
        """Affiche une table d'equipes."""
        table = self._table_frame(parent)
        tree = self._tree(("name", "players", "coaches", "country"), parent=table, height=22)
        self._tree_heading(tree, "name", "Equipe", 310)
        self._tree_heading(tree, "players", "Joueurs", 360)
        self._tree_heading(tree, "coaches", "Coachs", 260)
        self._tree_heading(tree, "country", "Pays", 170)
        for team in teams:
            oid = self._remember(team)
            tree.insert(
                "",
                "end",
                iid=oid,
                values=(team.name, player_names(team), coach_names(team), team.country or ""),
            )
        tree = self._pack_tree(table, tree)
        tree.bind("<Double-1>", lambda _e, t=tree: self._open_tree_object(t))
        self._open_selected_button(table, tree, "Ouvrir l'equipe selectionnee")

    def show_team(self, team, push=True):
        """Affiche le detail d'une equipe."""
        if push:
            self._push(lambda push=False: self.show_home(push=push))
        self._clear(team.name)
        self._title(team.name, f"{team.sport} | {team.country or 'Pays inconnu'}")

        self._info_grid(
            {
                "ID": team.id,
                "Sport": team.sport,
                "Pays": team.country or "",
                "Ville": team.city or "",
                "Sexe": team.sexe,
                "Joueurs": player_names(team),
                "Coachs": coach_names(team),
            }
        )

        comps = self._competitions_for_team(team)
        if comps:
            frame = self._section(self.content, "Competitions de cette equipe")
            self._competition_table(comps, parent=frame)

        if hasattr(team, "statistiques_saison"):
            frame = self._section(self.content, "Statistiques basket par saison")
            self._basketball_team_stats_view(frame, team, comps)

        frame = self._section(self.content, "Joueurs")
        if team.players:
            for player in sorted(team.players, key=lambda p: p.full_name()):
                self._link_row(
                    frame,
                    player.full_name(),
                    self._player_subtitle(player),
                    lambda p=player: self.show_player(p),
                )
        else:
            self._message("Aucun joueur rattache.", parent=frame)

        if team.coachs:
            frame = self._section(self.content, "Coachs")
            for coach in sorted(team.coachs, key=lambda c: c.full_name()):
                self._link_row(
                    frame,
                    coach.full_name(),
                    getattr(coach, "role", "") or "",
                    lambda c=coach: self.show_coach(c),
                )

    def show_player(self, player, push=True):
        """Affiche le detail d'un joueur."""
        if push:
            self._push(lambda push=False: self.show_home(push=push))
        self._clear(player.full_name())
        self._title(player.full_name(), self._player_subtitle(player))
        self._info_grid(
            {
                "ID": player.id,
                "Pays": player.country or "",
                "Equipe": player.team or "",
                "Poste": player.position or "",
                "Numero": player.number or "",
                "Taille": player.height or "",
                "Naissance": player.birthdate or "",
                "Sexe": player.sexe,
            }
        )
        teams = self._teams_for_player(player)
        if teams:
            frame = self._section(self.content, "Equipes liees")
            for team in teams:
                self._link_row(frame, team.name, team.sport, lambda t=team: self.show_team(t))

    def show_coach(self, coach, push=True):
        """Affiche le detail d'un coach."""
        if push:
            self._push(lambda push=False: self.show_home(push=push))
        self._clear(coach.full_name())
        self._title(coach.full_name(), getattr(coach, "role", "") or "Coach")
        self._info_grid(
            {
                "ID": coach.id,
                "Pays": coach.country or "",
                "Equipe": coach.team or "",
                "Role": getattr(coach, "role", "") or "",
                "Naissance": coach.birthdate or "",
                "Sexe": coach.sexe,
            }
        )

    def show_match(self, match, push=True):
        """Affiche le detail d'un match."""
        if push:
            self._push(lambda push=False: self.show_home(push=push))
        score_label = match.metadata.get("score_label")
        score_text = f"{match.score_team_1}-{match.score_team_2}"
        title_score = f"{score_text} {score_label}" if score_label else score_text
        score_row_label = score_label.capitalize() if score_label else "Score"
        title = f"{match.team_1.name} {title_score} {match.team_2.name}"
        self._clear("Match")
        self._title(
            title, f"{match.date_match or ''} | {match.stage or match.metadata.get('round') or ''}"
        )
        actions = tk.Frame(self.content, bg=COLORS["bg"])
        actions.pack(fill="x", padx=24, pady=8)
        self._action_button(actions, match.team_1.name, lambda: self.show_team(match.team_1)).pack(
            side="left", padx=(0, 8)
        )
        self._action_button(actions, match.team_2.name, lambda: self.show_team(match.team_2)).pack(
            side="left"
        )
        self._info_grid(
            {
                "ID": match.id,
                "Game ID": match.game_id,
                "Date": match.date_match or "",
                "Stage": match.stage or "",
                score_row_label: score_text,
                "Vainqueur": match.equipe_gagnante().name if match.equipe_gagnante() else "Nul",
                "Metadata": match.metadata,
            }
        )

        if hasattr(match, "stats_domicile") and hasattr(match, "stats_exterieur"):
            frame = self._section(self.content, "Statistiques basket")
            self._basketball_match_stats_view(frame, match)

    def _competition_table(self, competitions, parent=None):
        """Affiche une table de competitions."""
        parent = parent or self.content
        table = self._table_frame(parent, padx=0 if parent is not self.content else 24, pady=8)
        tree = self._tree(("name", "sport", "teams", "matches"), parent=table, height=22)
        self._tree_heading(tree, "name", "Competition", 330)
        self._tree_heading(tree, "sport", "Sport", 170)
        self._tree_heading(tree, "teams", "Equipes", 80)
        self._tree_heading(tree, "matches", "Matchs", 80)
        for comp in competitions:
            oid = self._remember(comp)
            tree.insert(
                "",
                "end",
                iid=oid,
                values=(comp.name, comp.sport, len(comp.equipes), len(comp.matchs)),
            )
        tree = self._pack_tree(table, tree)
        tree.bind("<Double-1>", lambda _e, t=tree: self._open_tree_object(t))
        self._open_selected_button(table, tree, "Ouvrir la competition selectionnee")

    def _open_tree_object(self, tree):
        """Ouvre l'element selectionne dans l'interface."""
        selected = tree.selection()
        if not selected:
            return
        obj = self.object_context.get(int(selected[0]), {}).get("object")
        if obj is None:
            return
        self._show_object(obj)

    def _show_object(self, obj):
        """Affiche un objet metier selon son type."""
        if hasattr(obj, "phases") and hasattr(obj, "matchs"):
            self.show_competition(obj)
        elif hasattr(obj, "team_1") and hasattr(obj, "score_team_1"):
            self.show_match(obj)
        elif hasattr(obj, "players") and hasattr(obj, "coachs"):
            self.show_team(obj)
        elif hasattr(obj, "full_name") and hasattr(obj, "position"):
            self.show_player(obj)
        elif hasattr(obj, "full_name"):
            self.show_coach(obj)

    def _remember(self, obj, **context):
        """Memorise un objet affichable et retourne son identifiant Tk."""
        oid = id(obj)
        self.object_context[oid] = {"object": obj, **context}
        return str(oid)

    def _tree(self, columns, parent=None, height=18):
        """Cree un tableau ttk avec les colonnes demandees."""
        parent = parent or self.content
        return ttk.Treeview(parent, columns=columns, show="headings", height=height)

    def _table_frame(self, parent, padx=0, pady=8):
        """Cree un conteneur pour un tableau."""
        frame = tk.Frame(parent, bg=COLORS["bg"])
        frame.pack(fill="both", expand=True, padx=padx, pady=pady)
        return frame

    def _pack_tree(self, parent, tree):
        """Installe un tableau avec une barre de defilement verticale."""
        tree_frame = tk.Frame(parent, bg=COLORS["bg"])
        tree_frame.pack(fill="both", expand=True)
        tree = self._clone_tree(tree, tree_frame)
        tree.pack(side="left", fill="both", expand=True)
        ybar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        ybar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=ybar.set)
        tree.bind("<Return>", lambda _e, t=tree: self._open_tree_object(t))
        return tree

    def _clone_tree(self, tree, parent):
        """Deplace le contenu d'un tableau vers un nouveau parent."""
        columns = tree["columns"]
        cloned = ttk.Treeview(parent, columns=columns, show="headings", height=tree["height"])
        for column in columns:
            heading = tree.heading(column)
            cloned.heading(column, text=heading.get("text", ""))
            cloned.column(
                column, width=tree.column(column, "width"), anchor=tree.column(column, "anchor")
            )
        for item in tree.get_children():
            cloned.insert("", "end", iid=item, values=tree.item(item, "values"))
        tree.destroy()
        return cloned

    def _open_selected_button(self, parent, tree, text):
        """Ouvre l'element selectionne dans l'interface."""
        bar = tk.Frame(parent, bg=COLORS["bg"])
        bar.pack(fill="x", pady=(6, 2))
        self._action_button(bar, text, lambda t=tree: self._open_tree_object(t)).pack(side="left")
        tk.Label(
            bar,
            text="Astuce: double-clic ou Entree marche aussi.",
            bg=COLORS["bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
        ).pack(side="left", padx=10)

    def _tree_heading(self, tree, name, text, width):
        """Configure l'en-tete et la largeur d'une colonne."""
        tree.heading(name, text=text)
        tree.column(name, width=width, anchor="w")

    def _title(self, title, subtitle=""):
        """Affiche le titre principal de la vue courante."""
        tk.Label(
            self.content,
            text=title,
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 24, "bold"),
            anchor="w",
        ).pack(fill="x", padx=24, pady=(22, 0))
        if subtitle:
            tk.Label(
                self.content,
                text=subtitle,
                bg=COLORS["bg"],
                fg=COLORS["muted"],
                font=("Segoe UI", 11),
                anchor="w",
            ).pack(fill="x", padx=24, pady=(2, 12))

    def _card(self, parent, title, subtitle, command):
        """Cree une carte cliquable."""
        frame = tk.Frame(
            parent,
            bg=COLORS["panel"],
            highlightbackground=COLORS["line"],
            highlightthickness=1,
            cursor="hand2",
        )
        frame.bind("<Button-1>", lambda _e: command())
        tk.Label(
            frame,
            text=title,
            bg=COLORS["panel"],
            fg=COLORS["text"],
            font=("Segoe UI", 13, "bold"),
            anchor="w",
        ).pack(fill="x", padx=14, pady=(12, 2))
        tk.Label(
            frame,
            text=subtitle,
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill="x", padx=14, pady=(0, 12))
        for child in frame.winfo_children():
            child.bind("<Button-1>", lambda _e: command())
        return frame

    def _section(self, parent, title):
        """Cree une section visuelle dans une vue."""
        frame = tk.Frame(parent, bg=COLORS["bg"])
        frame.pack(fill="both", expand=True, pady=(12, 4))
        tk.Label(
            frame,
            text=title,
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 13, "bold"),
            anchor="w",
        ).pack(fill="x")
        return frame

    def _stat(self, parent, label, value):
        """Cree un indicateur statistique compact."""
        frame = tk.Frame(
            parent, bg=COLORS["panel"], highlightbackground=COLORS["line"], highlightthickness=1
        )
        tk.Label(
            frame,
            text=str(value),
            bg=COLORS["panel"],
            fg=COLORS["accent"],
            font=("Segoe UI", 15, "bold"),
        ).pack(padx=14, pady=(7, 0))
        tk.Label(
            frame, text=label, bg=COLORS["panel"], fg=COLORS["muted"], font=("Segoe UI", 9)
        ).pack(padx=14, pady=(0, 8))
        return frame

    def _tab_button(self, parent, text, command):
        """Cree un bouton d'onglet."""
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=COLORS["panel"],
            fg=COLORS["text"],
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
        )

    def _action_button(self, parent, text, command):
        """Cree un bouton d'action principal."""
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=COLORS["accent"],
            fg="white",
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
        )

    def _link_row(self, parent, title, subtitle, command):
        """Cree une ligne cliquable avec titre et sous-titre."""
        row = tk.Frame(
            parent,
            bg=COLORS["panel"],
            highlightbackground=COLORS["line"],
            highlightthickness=1,
            cursor="hand2",
        )
        row.pack(fill="x", pady=3)
        row.bind("<Button-1>", lambda _e: command())
        tk.Label(
            row,
            text=title,
            bg=COLORS["panel"],
            fg=COLORS["accent_alt"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(8, 0))
        tk.Label(
            row,
            text=subtitle,
            bg=COLORS["panel"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 8))
        for child in row.winfo_children():
            child.bind("<Button-1>", lambda _e: command())

    def _info_grid(self, data):
        """Affiche des paires cle-valeur dans la vue courante."""
        frame = tk.Frame(
            self.content,
            bg=COLORS["panel"],
            highlightbackground=COLORS["line"],
            highlightthickness=1,
        )
        frame.pack(fill="x", padx=24, pady=10)
        for key, value in data.items():
            row = tk.Frame(frame, bg=COLORS["panel"])
            row.pack(fill="x", padx=14, pady=2)
            tk.Label(
                row,
                text=str(key),
                bg=COLORS["panel"],
                fg=COLORS["muted"],
                font=("Segoe UI", 9),
                width=16,
                anchor="w",
            ).pack(side="left")
            tk.Label(
                row,
                text=str(value),
                bg=COLORS["panel"],
                fg=COLORS["text"],
                font=("Segoe UI", 10),
                anchor="w",
                wraplength=850,
                justify="left",
            ).pack(side="left", fill="x", expand=True)

    def _message(self, text, parent=None, danger=False):
        """Affiche un message dans la vue courante."""
        parent = parent or self.content
        tk.Label(
            parent,
            text=text,
            bg=COLORS["bg"],
            fg=COLORS["danger"] if danger else COLORS["muted"],
            font=("Segoe UI", 11),
            anchor="w",
        ).pack(fill="x", padx=24, pady=16)

    def _group_matches_for_navigation(self, phase):
        """Regroupe les matchs d'une phase pour la navigation."""
        return group_matches_for_navigation(phase)

    def _teams_from_matches(self, matches):
        """Retourne les equipes presentes dans une liste de matchs."""
        return teams_from_matches(matches)

    def _standings_view(self, parent, matches, phase=None):
        """Affiche le classement calcule a partir de matchs."""
        rows = self._build_standings(matches, phase)
        if not rows:
            self._message("Classement indisponible.", parent=parent)
            return

        table = self._table_frame(parent)
        tree = self._tree(
            ("rank", "team", "points", "played", "wins", "draws", "losses", "diff"),
            parent=table,
            height=18,
        )
        self._tree_heading(tree, "rank", "#", 45)
        self._tree_heading(tree, "team", "Equipe", 310)
        self._tree_heading(tree, "points", "Pts", 70)
        self._tree_heading(tree, "played", "J", 55)
        self._tree_heading(tree, "wins", "V", 55)
        self._tree_heading(tree, "draws", "N", 55)
        self._tree_heading(tree, "losses", "D", 55)
        self._tree_heading(tree, "diff", "+/-", 70)

        for rank, row in enumerate(rows, start=1):
            oid = self._remember(row["team"])
            tree.insert(
                "",
                "end",
                iid=oid,
                values=(
                    rank,
                    row["team"].name,
                    row["points"],
                    row["played"],
                    row["wins"],
                    row["draws"],
                    row["losses"],
                    row["diff"],
                ),
            )

        tree = self._pack_tree(table, tree)
        tree.bind("<Double-1>", lambda _e, t=tree: self._open_tree_object(t))
        self._open_selected_button(table, tree, "Ouvrir l'equipe selectionnee")

    def _competition_standings_view(self, parent, competition):
        """Affiche les classements des phases d'une competition."""
        if not competition.phases:
            self._standings_view(parent, sorted(competition.matchs, key=self._match_sort_key))
            return

        for phase in competition.phases:
            frame = self._section(parent, getattr(phase, "name", "Phase"))
            self._phase_standings_view(frame, phase)

    def _phase_standings_view(self, parent, phase):
        """Affiche le classement adapte au type de phase."""
        for section in phase_standing_sections(phase):
            container = parent
            if section.title:
                container = self._section(parent, section.title)
            if section.message:
                self._message(section.message, parent=container)
            else:
                self._standings_rows_view(container, section.rows or [])

    def _should_show_selection_standings(self, phase):
        """Indique si une selection de matchs peut afficher un classement."""
        return should_show_selection_standings(phase)

    def _standings_rows_view(self, parent, rows):
        """Affiche des lignes de classement deja calculees."""
        if not rows:
            self._message("Classement indisponible.", parent=parent)
            return

        table = self._table_frame(parent)
        tree = self._tree(
            ("rank", "team", "points", "played", "wins", "draws", "losses", "diff"),
            parent=table,
            height=18,
        )
        self._tree_heading(tree, "rank", "#", 45)
        self._tree_heading(tree, "team", "Equipe", 310)
        self._tree_heading(tree, "points", "Pts", 70)
        self._tree_heading(tree, "played", "J", 55)
        self._tree_heading(tree, "wins", "V", 55)
        self._tree_heading(tree, "draws", "N", 55)
        self._tree_heading(tree, "losses", "D", 55)
        self._tree_heading(tree, "diff", "+/-", 70)

        for rank, row in enumerate(rows, start=1):
            oid = self._remember(row["team"])
            tree.insert(
                "",
                "end",
                iid=oid,
                values=(
                    rank,
                    row["team"].name,
                    row["points"],
                    row.get("played", ""),
                    row.get("wins", ""),
                    row.get("draws", ""),
                    row.get("losses", ""),
                    row.get("diff", ""),
                ),
            )

        tree = self._pack_tree(table, tree)
        tree.bind("<Double-1>", lambda _e, t=tree: self._open_tree_object(t))
        self._open_selected_button(table, tree, "Ouvrir l'equipe selectionnee")

    def _build_standings(self, matches, phase=None):
        """Construit les lignes de classement a partir des matchs."""
        return build_standings(matches, phase)

    def _match_sort_key(self, match):
        """Retourne la cle de tri chronologique d'un match."""
        return match_sort_key(match)

    def _competitions_for_team(self, team):
        """Retourne les competitions chargees contenant une equipe."""
        return competitions_for_team(team, self.store.all_loaded_competitions())

    def _basketball_team_stats_view(self, parent, team, competitions):
        """Affiche les statistiques basket d'une equipe par saison."""
        season_rows = basketball_team_season_stats(team, competitions)
        if not season_rows:
            self._message(
                "Charge d'abord une competition basket pour calculer les statistiques.",
                parent=parent,
            )
            return

        table = self._table_frame(parent)
        tree = self._tree(
            (
                "season",
                "record",
                "games",
                "ppg",
                "oppg",
                "fg",
                "three",
                "ft",
                "poss",
                "ppposs",
                "paposs",
                "netposs",
                "home",
                "away",
                "reb",
                "ast",
                "tov",
            ),
            parent=table,
            height=min(max(len(season_rows), 4), 12),
        )
        self._tree_heading(tree, "season", "Saison", 110)
        self._tree_heading(tree, "record", "Bilan", 80)
        self._tree_heading(tree, "games", "Matchs", 70)
        self._tree_heading(tree, "ppg", "Pts/m", 75)
        self._tree_heading(tree, "oppg", "Pts enc/m", 85)
        self._tree_heading(tree, "fg", "FG%", 65)
        self._tree_heading(tree, "three", "3P%", 65)
        self._tree_heading(tree, "ft", "FT%", 65)
        self._tree_heading(tree, "poss", "Poss/m", 75)
        self._tree_heading(tree, "ppposs", "Pts/poss", 80)
        self._tree_heading(tree, "paposs", "Enc/poss", 80)
        self._tree_heading(tree, "netposs", "Diff/poss", 80)
        self._tree_heading(tree, "home", "Dom.", 70)
        self._tree_heading(tree, "away", "Ext.", 70)
        self._tree_heading(tree, "reb", "Reb/m", 70)
        self._tree_heading(tree, "ast", "Ast/m", 70)
        self._tree_heading(tree, "tov", "Tov/m", 70)

        for season_row in season_rows:
            season = season_row.season
            stats = season_row.stats
            tree.insert(
                "",
                "end",
                values=(
                    season or "Toutes",
                    f"{stats['wins']}-{stats['losses']}",
                    stats["games"],
                    self._format_number(stats["points_per_game"]),
                    self._format_number(stats["points_allowed_per_game"]),
                    self._format_percentage(stats["field_goal_percentage"]),
                    self._format_percentage(stats["three_point_percentage"]),
                    self._format_percentage(stats["free_throw_percentage"]),
                    self._format_number(stats["possessions_per_game"]),
                    self._format_number(stats["points_per_possession"]),
                    self._format_number(stats["points_allowed_per_possession"]),
                    self._format_number(stats["net_points_per_possession"]),
                    stats["home_record"],
                    stats["away_record"],
                    self._format_number(stats["rebounds_per_game"]),
                    self._format_number(stats["assists_per_game"]),
                    self._format_number(stats["turnovers_per_game"]),
                ),
            )

        tree = self._pack_tree(table, tree)

    def _basketball_match_stats_view(self, parent, match):
        """Affiche les statistiques basket detaillees d'un match."""
        home_stats = match.stats_domicile()
        away_stats = match.stats_exterieur()

        summary = tk.Frame(parent, bg=COLORS["bg"])
        summary.pack(fill="x", pady=(2, 8))
        for label, value in [
            ("Ecart", match.ecart_score()),
            ("Domicile gagne", "Oui" if match.vainqueur_domicile() else "Non"),
            ("Diff rebonds", match.difference_rebonds()),
            ("Diff passes", match.difference_passes()),
            ("Pace", self._format_number(match.pace_estime())),
        ]:
            self._stat(summary, label, "" if value is None else value).pack(
                side="left", padx=(0, 8)
            )

        rows = [
            ("Points", "points", "number"),
            ("Possessions estimees", "estimated_possessions", "number"),
            ("Points par possession", "points_per_possession", "number"),
            ("Points encaisses par possession", "points_allowed_per_possession", "number"),
            ("Diff. points par possession", "net_points_per_possession", "number"),
            ("Pace estime", "estimated_pace", "number"),
            ("Tirs", ("field_goals_made", "field_goals_attempted"), "made_attempted"),
            ("FG%", "field_goal_percentage", "percentage"),
            ("3 pts", ("three_points_made", "three_points_attempted"), "made_attempted"),
            ("3P%", "three_point_percentage", "percentage"),
            ("LF", ("free_throws_made", "free_throws_attempted"), "made_attempted"),
            ("FT%", "free_throw_percentage", "percentage"),
            ("Rebonds off.", "offensive_rebounds", "number"),
            ("Rebonds def.", "defensive_rebounds", "number"),
            ("Rebonds", "rebounds", "number"),
            ("Passes", "assists", "number"),
            ("Interceptions", "steals", "number"),
            ("Contres", "blocks", "number"),
            ("Balles perdues", "turnovers", "number"),
            ("Fautes", "personal_fouls", "number"),
        ]

        table = self._table_frame(parent)
        tree = self._tree(("stat", "home", "away"), parent=table, height=len(rows))
        self._tree_heading(tree, "stat", "Statistique", 210)
        self._tree_heading(tree, "home", match.team_1.name, 260)
        self._tree_heading(tree, "away", match.team_2.name, 260)

        for label, key, mode in rows:
            tree.insert(
                "",
                "end",
                values=(
                    label,
                    self._format_basketball_match_value(home_stats, key, mode),
                    self._format_basketball_match_value(away_stats, key, mode),
                ),
            )

        self._pack_tree(table, tree)

    def _basketball_competition_stats_view(self, parent, competition):
        """Affiche les statistiques basket d'une competition."""
        summary = competition.statistiques_competition()
        stats_bar = tk.Frame(parent, bg=COLORS["bg"])
        stats_bar.pack(fill="x", pady=(2, 8))

        best_attack = summary.get("meilleure_attaque")
        best_defense = summary.get("meilleure_defense")
        best_net = summary.get("meilleur_net_rating")
        best_three = summary.get("meilleur_pourcentage_3_points")
        for label, value in [
            ("Matchs", summary.get("matchs")),
            ("Pts/match", self._format_number(summary.get("points_par_match"))),
            ("Meilleure attaque", best_attack["team"].name if best_attack else ""),
            ("Meilleure defense", best_defense["team"].name if best_defense else ""),
            ("Meilleure diff/poss", best_net["team"].name if best_net else ""),
            ("Meilleur 3P%", best_three["team"].name if best_three else ""),
        ]:
            self._stat(stats_bar, label, value).pack(side="left", padx=(0, 8))

        frame = self._section(parent, "Classement general")
        self._basketball_competition_ranking_view(frame, competition.classement_basket())

        if hasattr(competition, "classement_par_conference"):
            frame = self._section(parent, "Classement par conference")
            self._basketball_conference_rankings_view(
                frame, competition.classement_par_conference()
            )

        frame = self._section(parent, "Classement domicile")
        self._basketball_competition_ranking_view(frame, competition.classement_domicile())

        if hasattr(competition, "classement_domicile_par_conference"):
            frame = self._section(parent, "Classement domicile par conference")
            self._basketball_conference_rankings_view(
                frame, competition.classement_domicile_par_conference()
            )

        frame = self._section(parent, "Classement exterieur")
        self._basketball_competition_ranking_view(frame, competition.classement_exterieur())

        if hasattr(competition, "classement_exterieur_par_conference"):
            frame = self._section(parent, "Classement exterieur par conference")
            self._basketball_conference_rankings_view(
                frame, competition.classement_exterieur_par_conference()
            )

    def _basketball_conference_rankings_view(self, parent, rankings_by_conference):
        """Affiche des classements basket regroupes par conference."""
        if not rankings_by_conference:
            self._message("Classement indisponible.", parent=parent)
            return

        for conference, rows in rankings_by_conference.items():
            frame = self._section(parent, conference)
            self._basketball_competition_ranking_view(frame, rows)

    def _basketball_competition_ranking_view(self, parent, rows):
        """Affiche un classement basket deja calcule."""
        if not rows:
            self._message("Classement indisponible.", parent=parent)
            return

        table = self._table_frame(parent)
        tree = self._tree(
            (
                "rank",
                "team",
                "record",
                "pct",
                "diff",
                "ppg",
                "oppg",
                "poss",
                "ppposs",
                "paposs",
                "netposs",
                "three",
            ),
            parent=table,
            height=min(max(len(rows), 6), 18),
        )
        self._tree_heading(tree, "rank", "#", 45)
        self._tree_heading(tree, "team", "Equipe", 240)
        self._tree_heading(tree, "record", "Bilan", 70)
        self._tree_heading(tree, "pct", "%V", 65)
        self._tree_heading(tree, "diff", "+/-", 65)
        self._tree_heading(tree, "ppg", "Pts/m", 70)
        self._tree_heading(tree, "oppg", "Enc/m", 70)
        self._tree_heading(tree, "poss", "Poss/m", 75)
        self._tree_heading(tree, "ppposs", "Pts/poss", 80)
        self._tree_heading(tree, "paposs", "Enc/poss", 80)
        self._tree_heading(tree, "netposs", "Diff/poss", 80)
        self._tree_heading(tree, "three", "3P%", 65)

        for rank, row in enumerate(rows, start=1):
            oid = self._remember(row["team"])
            tree.insert(
                "",
                "end",
                iid=oid,
                values=(
                    rank,
                    row["team"].name,
                    f"{row['wins']}-{row['losses']}",
                    self._format_percentage(row["win_percentage"]),
                    row["point_difference"],
                    self._format_number(row["points_per_game"]),
                    self._format_number(row["points_allowed_per_game"]),
                    self._format_number(row["possessions_per_game"]),
                    self._format_number(row["points_per_possession"]),
                    self._format_number(row["points_allowed_per_possession"]),
                    self._format_number(row["net_points_per_possession"]),
                    self._format_percentage(row["three_point_percentage"]),
                ),
            )

        tree = self._pack_tree(table, tree)
        tree.bind("<Double-1>", lambda _e, t=tree: self._open_tree_object(t))
        self._open_selected_button(table, tree, "Ouvrir l'equipe selectionnee")

    def _format_basketball_match_value(self, stats, key, mode):
        """Formate une valeur pour l'affichage."""
        if mode == "made_attempted":
            made_key, attempted_key = key
            made = stats.get(made_key)
            attempted = stats.get(attempted_key)
            if made is None and attempted is None:
                return ""
            return f"{self._format_number(made)} / {self._format_number(attempted)}"
        if mode == "percentage":
            return self._format_percentage(stats.get(key))
        return self._format_number(stats.get(key))

    @staticmethod
    def _format_number(value):
        """Formate une valeur pour l'affichage."""
        if value is None:
            return ""
        return f"{float(value):.2f}".rstrip("0").rstrip(".")

    @staticmethod
    def _format_percentage(value):
        """Formate une valeur pour l'affichage."""
        if value is None:
            return ""
        return f"{float(value) * 100:.1f}%"

    def _teams_for_player(self, player):
        """Retourne les equipes chargees contenant un joueur."""
        return teams_for_player(player, self.store.all_loaded_competitions())

    def _player_subtitle(self, player):
        """Construit le sous-titre affiche pour un joueur."""
        parts = [
            player.country or "",
            player.position or "",
            f"{player.height} cm" if player.height else "",
        ]
        return " | ".join(part for part in parts if part)


def main() -> None:
    """Lance l'interface graphique."""
    app = DataBrowser()
    app.mainloop()


if __name__ == "__main__":
    main()
