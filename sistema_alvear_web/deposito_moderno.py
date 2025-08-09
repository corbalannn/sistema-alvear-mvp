import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import tkinter.font as tkFont
from datetime import datetime
import sqlite3

# Configuración de colores moderna estilo Balanz
class Colors:
    # Paleta principal
    PRIMARY = "#1B365D"      # Azul profundo Balanz
    SECONDARY = "#2C5282"    # Azul medio
    ACCENT = "#3182CE"       # Azul claro
    SUCCESS = "#38A169"      # Verde éxito
    WARNING = "#D69E2E"      # Amarillo advertencia
    ERROR = "#E53E3E"        # Rojo error
    
    # Fondos
    BG_PRIMARY = "#F7FAFC"   # Fondo principal claro
    BG_SECONDARY = "#EDF2F7" # Fondo secundario
    BG_CARD = "#FFFFFF"      # Fondo tarjetas
    
    # Textos
    TEXT_PRIMARY = "#1A202C"  # Texto principal
    TEXT_SECONDARY = "#4A5568" # Texto secundario
    TEXT_MUTED = "#718096"    # Texto atenuado
    TEXT_WHITE = "#FFFFFF"    # Texto blanco
    
    # Bordes y divisores
    BORDER = "#E2E8F0"       # Bordes
    DIVIDER = "#CBD5E0"      # Divisores

class ModernEntry(tk.Frame):
    """Entry personalizado con estilo moderno"""
    def __init__(self, parent, placeholder="", **kwargs):
        super().__init__(parent, bg=Colors.BG_CARD)
        
        self.placeholder = placeholder
        self.entry = tk.Entry(
            self,
            font=("Segoe UI", 11),
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_PRIMARY,
            bd=0,
            relief="flat",
            **kwargs
        )
        self.entry.pack(fill="both", expand=True, padx=12, pady=8)
        
        # Configurar placeholder
        if placeholder:
            self.entry.insert(0, placeholder)
            self.entry.config(fg=Colors.TEXT_MUTED)
            self.entry.bind("<FocusIn>", self._on_focus_in)
            self.entry.bind("<FocusOut>", self._on_focus_out)
        
        # Borde del frame
        self.config(highlightbackground=Colors.BORDER, highlightthickness=1)
        
    def _on_focus_in(self, event):
        if self.entry.get() == self.placeholder:
            self.entry.delete(0, tk.END)
            self.entry.config(fg=Colors.TEXT_PRIMARY)
        self.config(highlightbackground=Colors.ACCENT, highlightthickness=2)
    
    def _on_focus_out(self, event):
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)
            self.entry.config(fg=Colors.TEXT_MUTED)
        self.config(highlightbackground=Colors.BORDER, highlightthickness=1)
    
    def get(self):
        value = self.entry.get()
        return "" if value == self.placeholder else value
    
    def set(self, value):
        self.entry.delete(0, tk.END)
        if value:
            self.entry.insert(0, value)
            self.entry.config(fg=Colors.TEXT_PRIMARY)
        else:
            self.entry.insert(0, self.placeholder)
            self.entry.config(fg=Colors.TEXT_MUTED)
    
    def delete(self, first, last):
        self.entry.delete(first, last)

class ModernCombobox(tk.Frame):
    """Combobox personalizado con estilo moderno"""
    def __init__(self, parent, values=None, **kwargs):
        super().__init__(parent, bg=Colors.BG_CARD)
        
        self.combo = ttk.Combobox(
            self,
            values=values or [],
            font=("Segoe UI", 11),
            state="readonly",
            **kwargs
        )
        self.combo.pack(fill="both", expand=True, padx=8, pady=6)
        
        # Configurar estilo
        self.config(highlightbackground=Colors.BORDER, highlightthickness=1)
        self.combo.bind("<FocusIn>", self._on_focus)
        self.combo.bind("<FocusOut>", self._on_unfocus)
    
    def _on_focus(self, event):
        self.config(highlightbackground=Colors.ACCENT, highlightthickness=2)
    
    def _on_unfocus(self, event):
        self.config(highlightbackground=Colors.BORDER, highlightthickness=1)
    
    def get(self):
        return self.combo.get()
    
    def set(self, value):
        self.combo.set(value)
    
    def configure(self, **kwargs):
        self.combo.configure(**kwargs)
    
    def bind(self, event, handler):
        self.combo.bind(event, handler)

class ModernButton(tk.Button):
    """Botón personalizado con estilo moderno"""
    def __init__(self, parent, text="", style="primary", **kwargs):
        
        if style == "primary":
            bg_color = Colors.PRIMARY
            fg_color = Colors.TEXT_WHITE
            hover_color = Colors.SECONDARY
        elif style == "success":
            bg_color = Colors.SUCCESS
            fg_color = Colors.TEXT_WHITE
            hover_color = "#2F855A"
        elif style == "warning":
            bg_color = Colors.WARNING
            fg_color = Colors.TEXT_WHITE
            hover_color = "#B7791F"
        elif style == "danger":
            bg_color = Colors.ERROR
            fg_color = Colors.TEXT_WHITE
            hover_color = "#C53030"
        else:  # secondary
            bg_color = Colors.BG_SECONDARY
            fg_color = Colors.TEXT_PRIMARY
            hover_color = Colors.DIVIDER
        
        super().__init__(
            parent,
            text=text,
            font=("Segoe UI", 11, "bold"),
            bg=bg_color,
            fg=fg_color,
            bd=0,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=10,
            **kwargs
        )
        
        self.default_bg = bg_color
        self.hover_bg = hover_color
        
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
    
    def _on_enter(self, event):
        self.config(bg=self.hover_bg)
    
    def _on_leave(self, event):
        self.config(bg=self.default_bg)

class ModernCard(tk.Frame):
    """Tarjeta con sombra y estilo moderno"""
    def __init__(self, parent, title="", **kwargs):
        super().__init__(parent, bg=Colors.BG_PRIMARY, **kwargs)
        
        # Frame interno con fondo blanco
        self.card_frame = tk.Frame(self, bg=Colors.BG_CARD, padx=20, pady=20)
        self.card_frame.pack(fill="both", expand=True, padx=2, pady=2)
        
        if title:
            title_label = tk.Label(
                self.card_frame,
                text=title,
                font=("Segoe UI", 16, "bold"),
                bg=Colors.BG_CARD,
                fg=Colors.TEXT_PRIMARY
            )
            title_label.pack(anchor="w", pady=(0, 15))
            
            # Línea divisora
            divider = tk.Frame(self.card_frame, height=2, bg=Colors.DIVIDER)
            divider.pack(fill="x", pady=(0, 15))

class SidebarButton(tk.Button):
    """Botón del sidebar con estilo especial"""
    def __init__(self, parent, text="", icon="", is_active=False, **kwargs):
        
        bg_color = Colors.PRIMARY if is_active else Colors.BG_CARD
        fg_color = Colors.TEXT_WHITE if is_active else Colors.TEXT_PRIMARY
        
        super().__init__(
            parent,
            text=f"  {icon} {text}",
            font=("Segoe UI", 12, "bold" if is_active else "normal"),
            bg=bg_color,
            fg=fg_color,
            bd=0,
            relief="flat",
            cursor="hand2",
            anchor="w",
            padx=20,
            pady=15,
            **kwargs
        )
        
        self.is_active = is_active
        self.normal_bg = Colors.BG_CARD
        self.active_bg = Colors.PRIMARY
        self.hover_bg = Colors.BG_SECONDARY
        
        if not is_active:
            self.bind("<Enter>", self._on_enter)
            self.bind("<Leave>", self._on_leave)
    
    def _on_enter(self, event):
        if not self.is_active:
            self.config(bg=self.hover_bg)
    
    def _on_leave(self, event):
        if not self.is_active:
            self.config(bg=self.normal_bg)
    
    def set_active(self, active):
        self.is_active = active
        if active:
            self.config(bg=self.active_bg, fg=Colors.TEXT_WHITE, font=("Segoe UI", 12, "bold"))
            self.unbind("<Enter>")
            self.unbind("<Leave>")
        else:
            self.config(bg=self.normal_bg, fg=Colors.TEXT_PRIMARY, font=("Segoe UI", 12, "normal"))
            self.bind("<Enter>", self._on_enter)
            self.bind("<Leave>", self._on_leave)

class DepositoApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Gestión de Depósito de Hilos - Balanz Style")
        self.root.geometry("1400x800")
        self.root.configure(bg=Colors.BG_PRIMARY)
        self.root.state('zoomed')  # Maximizar en Windows
        
        # Datos del sistema (mantenemos la lógica original)
        self.catalogo_de_hilos = {
            "Algodón":{
                "10/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
                "12/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
                "14/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
                "16/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
                "20/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
                "24/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
                "28/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
                "30/1":{ "caracteristica": ["Peinado", "Cardado", "Super Cardado", "Open End"] },
            },
            "Snow": ["20/1", "30/1"],
            "Spun": ["24/1", "30/1"],
            "Poal": ["10/1", "20/1", "24/1", "30/1"],
            "Melange": {
                "20/1": { "Porcentaje": ["6%", "15%", "25%", "50%", "75%", "100%"] },
                "24/1": { "Porcentaje": ["6%", "15%", "25%", "50%", "75%", "100%"] },
                "30/1": { "Porcentaje": ["6%", "15%", "25%", "50%", "75%", "100%"] },
            },
            "Poliester": ["75/72", "75/36", "150/48", "150/144"],
            "Elastano": ["20", "40", "70"]
        }
        
        self.lista_de_colores = {
            "crudo": {},
            "blanco": {},
            "negro": {}
        }
        
        self.formato_del_hilo = {
            "cajas": None,
            "Palletizado": None
        }
        
        # Umbrales de stock bajo por tipo de hilo
        self.umbrales_stock_bajo = {
            "Algodón": {"cajas": 10, "Palletizado": 3},
            "Snow": {"cajas": 8, "Palletizado": 2},
            "Spun": {"cajas": 8, "Palletizado": 2},
            "Poal": {"cajas": 12, "Palletizado": 4},
            "Melange": {"cajas": 6, "Palletizado": 2},
            "Poliester": {"cajas": 5, "Palletizado": 1},
            "Elastano": {"cajas": 3, "Palletizado": 1}
        }
        
        self.stock = self.cargar_stock()
        self.current_view = "ingreso"
        
        # Cargar configuración de umbrales personalizados
        self.cargar_configuracion_umbrales()
        
        self.setup_ui()
        self.mostrar_ingreso()
    
    def setup_ui(self):
        """Configurar la interfaz principal"""
        # Header
        self.create_header()
        
        # Container principal
        main_container = tk.Frame(self.root, bg=Colors.BG_PRIMARY)
        main_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Sidebar
        self.create_sidebar(main_container)
        
        # Content area
        self.create_content_area(main_container)
    
    def create_header(self):
        """Crear header con título y información"""
        header = tk.Frame(self.root, bg=Colors.PRIMARY, height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        # Título
        title_label = tk.Label(
            header,
            text="🏭 Gestión de Depósito de Hilos",
            font=("Segoe UI", 24, "bold"),
            bg=Colors.PRIMARY,
            fg=Colors.TEXT_WHITE
        )
        title_label.pack(side="left", padx=30, pady=20)
        
        # Información adicional
        info_frame = tk.Frame(header, bg=Colors.PRIMARY)
        info_frame.pack(side="right", padx=30, pady=20)
        
        date_label = tk.Label(
            info_frame,
            text=f"📅 {datetime.now().strftime('%d/%m/%Y')}",
            font=("Segoe UI", 12),
            bg=Colors.PRIMARY,
            fg=Colors.TEXT_WHITE
        )
        date_label.pack(anchor="e")
        
        time_label = tk.Label(
            info_frame,
            text=f"🕐 {datetime.now().strftime('%H:%M')}",
            font=("Segoe UI", 12),
            bg=Colors.PRIMARY,
            fg=Colors.TEXT_WHITE
        )
        time_label.pack(anchor="e")
    
    def create_sidebar(self, parent):
        """Crear sidebar de navegación"""
        self.sidebar = tk.Frame(parent, bg=Colors.BG_CARD, width=250)
        self.sidebar.pack(side="left", fill="y", padx=(0, 20))
        self.sidebar.pack_propagate(False)
        
        # Título del sidebar
        sidebar_title = tk.Label(
            self.sidebar,
            text="MENÚ PRINCIPAL",
            font=("Segoe UI", 14, "bold"),
            bg=Colors.BG_CARD,
            fg=Colors.TEXT_MUTED
        )
        sidebar_title.pack(pady=(30, 20), padx=20)
        
        # Botones de navegación
        self.sidebar_buttons = {}
        
        buttons_config = [
            ("ingreso", "📥", "Ingreso de Material"),
            ("egreso", "📤", "Egreso de Material"),
            ("stock", "📊", "Control de Stock"),
            ("reportes", "📈", "Reportes")
        ]
        
        for key, icon, text in buttons_config:
            btn = SidebarButton(
                self.sidebar,
                text=text,
                icon=icon,
                is_active=(key == "ingreso"),
                command=lambda k=key: self.change_view(k)
            )
            btn.pack(fill="x", padx=15, pady=2)
            self.sidebar_buttons[key] = btn
    
    def create_content_area(self, parent):
        """Crear área de contenido principal"""
        self.content_frame = tk.Frame(parent, bg=Colors.BG_PRIMARY)
        self.content_frame.pack(side="right", fill="both", expand=True)
        
        # Crear los diferentes frames de contenido
        self.create_ingreso_frame()
        self.create_egreso_frame()
        self.create_stock_frame()
        self.create_reportes_frame()
    
    def create_ingreso_frame(self):
        """Crear frame de ingreso"""
        self.frame_ingreso = tk.Frame(self.content_frame, bg=Colors.BG_PRIMARY)
        
        # Título de la sección
        title_frame = tk.Frame(self.frame_ingreso, bg=Colors.BG_PRIMARY)
        title_frame.pack(fill="x", pady=(0, 20))
        
        section_title = tk.Label(
            title_frame,
            text="📥 Ingreso de Material",
            font=("Segoe UI", 20, "bold"),
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_PRIMARY
        )
        section_title.pack(side="left")
        
        # Grid de tarjetas
        cards_frame = tk.Frame(self.frame_ingreso, bg=Colors.BG_PRIMARY)
        cards_frame.pack(fill="both", expand=True)
        
        # Tarjeta de formulario principal
        form_card = ModernCard(cards_frame, title="Información del Material")
        form_card.pack(fill="x", pady=(0, 20))
        
        # Crear formulario en grid
        form_grid = tk.Frame(form_card.card_frame, bg=Colors.BG_CARD)
        form_grid.pack(fill="x")
        
        # Fila 1
        row1 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row1.pack(fill="x", pady=(0, 15))
        
        # Tipo de hilado
        tipo_frame = tk.Frame(row1, bg=Colors.BG_CARD)
        tipo_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(tipo_frame, text="Tipo de Hilado", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_tipo_ingreso = ModernCombobox(tipo_frame, values=list(self.catalogo_de_hilos.keys()))
        self.combo_tipo_ingreso.pack(fill="x")
        self.combo_tipo_ingreso.bind("<<ComboboxSelected>>", self.actualizar_titulos_ingreso)
        
        # Título
        titulo_frame = tk.Frame(row1, bg=Colors.BG_CARD)
        titulo_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(titulo_frame, text="Título", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_titulo_ingreso = ModernCombobox(titulo_frame)
        self.combo_titulo_ingreso.pack(fill="x")
        self.combo_titulo_ingreso.bind("<<ComboboxSelected>>", self.actualizar_caracteristicas_ingreso)
        
        # Fila 2
        row2 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row2.pack(fill="x", pady=(0, 15))
        
        # Característica
        carac_frame = tk.Frame(row2, bg=Colors.BG_CARD)
        carac_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.label_caracteristica_ingreso = tk.Label(carac_frame, text="Característica", font=("Segoe UI", 11, "bold"), 
                                                    bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        self.label_caracteristica_ingreso.pack(anchor="w", pady=(0, 5))
        self.combo_caracteristica_ingreso = ModernCombobox(carac_frame)
        self.combo_caracteristica_ingreso.pack(fill="x")
        
        # Color
        color_frame = tk.Frame(row2, bg=Colors.BG_CARD)
        color_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(color_frame, text="Color", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_color_ingreso = ModernCombobox(color_frame, values=list(self.lista_de_colores.keys()))
        self.combo_color_ingreso.pack(fill="x")
        
        # Fila 3
        row3 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row3.pack(fill="x", pady=(0, 15))
        
        # Formato
        formato_frame = tk.Frame(row3, bg=Colors.BG_CARD)
        formato_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(formato_frame, text="Formato", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_formato_ingreso = ModernCombobox(formato_frame, values=list(self.formato_del_hilo.keys()))
        self.combo_formato_ingreso.pack(fill="x")
        self.combo_formato_ingreso.bind("<<ComboboxSelected>>", self.actualizar_parametros_formato)
        
        # Lote
        lote_frame = tk.Frame(row3, bg=Colors.BG_CARD)
        lote_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(lote_frame, text="Lote", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_lote = ModernEntry(lote_frame, placeholder="Ingrese el lote")
        self.entry_lote.pack(fill="x")
        
        # Fila 4 - Ubicación/Depósito
        row4 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row4.pack(fill="x", pady=(0, 15))
        
        # Ubicación
        ubicacion_frame = tk.Frame(row4, bg=Colors.BG_CARD)
        ubicacion_frame.pack(fill="x")
        tk.Label(ubicacion_frame, text="Ubicación/Depósito", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_ubicacion_ingreso = ModernCombobox(ubicacion_frame, values=[
            "Deposito de descarga",
            "Deposito principal", 
            "Deposito tejeduria",
            "Deposito auxiliar"
        ])
        self.combo_ubicacion_ingreso.pack(fill="x")
        
        # Tarjetas de formato
        self.create_formato_cards(cards_frame)
        
        # Botón de acción
        btn_frame = tk.Frame(form_card.card_frame, bg=Colors.BG_CARD)
        btn_frame.pack(fill="x", pady=(20, 0))
        
        self.btn_agregar = ModernButton(btn_frame, text="➕ Agregar al Stock", style="success", command=self.agregar_a_stock)
        self.btn_agregar.pack(side="right")
    
    def create_formato_cards(self, parent):
        """Crear tarjetas para parámetros de formato"""
        # Tarjeta de cajas
        self.card_cajas = ModernCard(parent, title="📦 Parámetros de Cajas")
        
        cajas_grid = tk.Frame(self.card_cajas.card_frame, bg=Colors.BG_CARD)
        cajas_grid.pack(fill="x")
        
        # Grid 2x2 para cajas
        cajas_row1 = tk.Frame(cajas_grid, bg=Colors.BG_CARD)
        cajas_row1.pack(fill="x", pady=(0, 15))
        
        # Cantidad de cajas
        cant_cajas_frame = tk.Frame(cajas_row1, bg=Colors.BG_CARD)
        cant_cajas_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(cant_cajas_frame, text="Cantidad de Cajas", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_cajas = ModernEntry(cant_cajas_frame, placeholder="0")
        self.entry_cajas.pack(fill="x")
        
        # Kilos por caja
        kilos_caja_frame = tk.Frame(cajas_row1, bg=Colors.BG_CARD)
        kilos_caja_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(kilos_caja_frame, text="Kilos por Caja", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_kilos_caja = ModernEntry(kilos_caja_frame, placeholder="0.0")
        self.entry_kilos_caja.pack(fill="x")
        
        cajas_row2 = tk.Frame(cajas_grid, bg=Colors.BG_CARD)
        cajas_row2.pack(fill="x")
        
        # Conos por caja
        conos_caja_frame = tk.Frame(cajas_row2, bg=Colors.BG_CARD)
        conos_caja_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(conos_caja_frame, text="Conos por Caja", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_conos_caja = ModernEntry(conos_caja_frame, placeholder="0")
        self.entry_conos_caja.pack(fill="x")
        
        # Descripción del cono
        desc_caja_frame = tk.Frame(cajas_row2, bg=Colors.BG_CARD)
        desc_caja_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(desc_caja_frame, text="Descripción del Cono", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_desc_caja = ModernEntry(desc_caja_frame, placeholder="Descripción")
        self.entry_desc_caja.pack(fill="x")
        
        # Tarjeta de pallets
        self.card_pallets = ModernCard(parent, title="🚛 Parámetros de Palletizado")
        
        pallets_grid = tk.Frame(self.card_pallets.card_frame, bg=Colors.BG_CARD)
        pallets_grid.pack(fill="x")
        
        # Grid 2x2 para pallets
        pallets_row1 = tk.Frame(pallets_grid, bg=Colors.BG_CARD)
        pallets_row1.pack(fill="x", pady=(0, 15))
        
        # Cantidad de pallets
        cant_pallets_frame = tk.Frame(pallets_row1, bg=Colors.BG_CARD)
        cant_pallets_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(cant_pallets_frame, text="Cantidad de Pallets", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_pallets = ModernEntry(cant_pallets_frame, placeholder="0")
        self.entry_pallets.pack(fill="x")
        
        # Kilos por pallet
        kilos_pallet_frame = tk.Frame(pallets_row1, bg=Colors.BG_CARD)
        kilos_pallet_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(kilos_pallet_frame, text="Kilos por Pallet", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_kilos_pallet = ModernEntry(kilos_pallet_frame, placeholder="0.0")
        self.entry_kilos_pallet.pack(fill="x")
        
        pallets_row2 = tk.Frame(pallets_grid, bg=Colors.BG_CARD)
        pallets_row2.pack(fill="x")
        
        # Conos por pallet
        conos_pallet_frame = tk.Frame(pallets_row2, bg=Colors.BG_CARD)
        conos_pallet_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(conos_pallet_frame, text="Conos por Pallet", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_conos_pallet = ModernEntry(conos_pallet_frame, placeholder="0")
        self.entry_conos_pallet.pack(fill="x")
        
        # Descripción del cono
        desc_pallet_frame = tk.Frame(pallets_row2, bg=Colors.BG_CARD)
        desc_pallet_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(desc_pallet_frame, text="Descripción del Cono", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_desc_pallet = ModernEntry(desc_pallet_frame, placeholder="Descripción")
        self.entry_desc_pallet.pack(fill="x")
        
        # Ocultar ambas tarjetas inicialmente
        self.card_cajas.pack_forget()
        self.card_pallets.pack_forget()
    
    def create_egreso_frame(self):
        """Crear frame de egreso"""
        self.frame_egreso = tk.Frame(self.content_frame, bg=Colors.BG_PRIMARY)
        
        # Título de la sección
        title_frame = tk.Frame(self.frame_egreso, bg=Colors.BG_PRIMARY)
        title_frame.pack(fill="x", pady=(0, 20))
        
        section_title = tk.Label(
            title_frame,
            text="📤 Egreso de Material",
            font=("Segoe UI", 20, "bold"),
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_PRIMARY
        )
        section_title.pack(side="left")
        
        # Formulario de egreso
        form_card = ModernCard(self.frame_egreso, title="Seleccionar Material para Egreso")
        form_card.pack(fill="x", pady=(0, 20))
        
        # Implementar formulario similar al de ingreso pero para egreso
        # (Por brevedad, mantengo la estructura similar)
        self.create_egreso_form(form_card.card_frame)
    
    def create_egreso_form(self, parent):
        """Crear formulario de egreso"""
        form_grid = tk.Frame(parent, bg=Colors.BG_CARD)
        form_grid.pack(fill="x")
        
        # Fila 1 - Tipo y Título
        row1 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row1.pack(fill="x", pady=(0, 15))
        
        # Tipo de hilado
        tipo_frame = tk.Frame(row1, bg=Colors.BG_CARD)
        tipo_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(tipo_frame, text="Tipo de Hilado", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_tipo_egreso = ModernCombobox(tipo_frame, values=list(self.catalogo_de_hilos.keys()))
        self.combo_tipo_egreso.pack(fill="x")
        self.combo_tipo_egreso.bind("<<ComboboxSelected>>", self.actualizar_titulos_egreso)
        
        # Título
        titulo_frame = tk.Frame(row1, bg=Colors.BG_CARD)
        titulo_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(titulo_frame, text="Título", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_titulo_egreso = ModernCombobox(titulo_frame)
        self.combo_titulo_egreso.pack(fill="x")
        self.combo_titulo_egreso.bind("<<ComboboxSelected>>", self.actualizar_caracteristicas_egreso)
        
        # Fila 2 - Característica y Color
        row2 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row2.pack(fill="x", pady=(0, 15))
        
        # Característica
        carac_frame = tk.Frame(row2, bg=Colors.BG_CARD)
        carac_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.label_caracteristica_egreso = tk.Label(carac_frame, text="Característica", font=("Segoe UI", 11, "bold"), 
                                                   bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY)
        self.label_caracteristica_egreso.pack(anchor="w", pady=(0, 5))
        self.combo_caracteristica_egreso = ModernCombobox(carac_frame)
        self.combo_caracteristica_egreso.pack(fill="x")
        self.combo_caracteristica_egreso.bind("<<ComboboxSelected>>", self.actualizar_formato_egreso)
        
        # Color
        color_frame = tk.Frame(row2, bg=Colors.BG_CARD)
        color_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(color_frame, text="Color", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_color_egreso = ModernCombobox(color_frame, values=list(self.lista_de_colores.keys()))
        self.combo_color_egreso.pack(fill="x")
        self.combo_color_egreso.bind("<<ComboboxSelected>>", self.actualizar_formato_egreso)
        
        # Fila 3 - Formato y Lote
        row3 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row3.pack(fill="x", pady=(0, 15))
        
        # Formato
        formato_frame = tk.Frame(row3, bg=Colors.BG_CARD)
        formato_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(formato_frame, text="Formato", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_formato_egreso = ModernCombobox(formato_frame)
        self.combo_formato_egreso.pack(fill="x")
        self.combo_formato_egreso.bind("<<ComboboxSelected>>", self.actualizar_lotes_egreso)
        
        # Ubicación
        ubicacion_egreso_frame = tk.Frame(row3, bg=Colors.BG_CARD)
        ubicacion_egreso_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(ubicacion_egreso_frame, text="Ubicación", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_ubicacion_egreso = ModernCombobox(ubicacion_egreso_frame)
        self.combo_ubicacion_egreso.pack(fill="x")
        self.combo_ubicacion_egreso.bind("<<ComboboxSelected>>", self.actualizar_lotes_egreso)
        
        # Fila 4 - Lote
        row4 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row4.pack(fill="x", pady=(0, 15))
        
        # Lote
        lote_frame = tk.Frame(row4, bg=Colors.BG_CARD)
        lote_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(lote_frame, text="Lote", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_lote_egreso = ModernCombobox(lote_frame)
        self.combo_lote_egreso.pack(fill="x")
        self.combo_lote_egreso.bind("<<ComboboxSelected>>", self.actualizar_stock_disponible)
        
        # Fila 5 - Cantidad a egresar
        row5 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row5.pack(fill="x", pady=(0, 15))
        
        # Cantidad disponible (readonly)
        disponible_frame = tk.Frame(row5, bg=Colors.BG_CARD)
        disponible_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(disponible_frame, text="Stock Disponible", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_stock_disponible = ModernEntry(disponible_frame, placeholder="0")
        self.entry_stock_disponible.pack(fill="x")
        self.entry_stock_disponible.entry.config(state="readonly")
        
        # Cantidad a egresar
        cantidad_frame = tk.Frame(row5, bg=Colors.BG_CARD)
        cantidad_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(cantidad_frame, text="Cantidad a Egresar", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_cantidad_egreso = ModernEntry(cantidad_frame, placeholder="Ingrese cantidad")
        self.entry_cantidad_egreso.pack(fill="x")
        
        # Motivo del egreso
        row6 = tk.Frame(form_grid, bg=Colors.BG_CARD)
        row6.pack(fill="x", pady=(0, 15))
        
        motivo_frame = tk.Frame(row6, bg=Colors.BG_CARD)
        motivo_frame.pack(fill="x")
        tk.Label(motivo_frame, text="Motivo del Egreso", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.combo_motivo_egreso = ModernCombobox(motivo_frame, values=[
            "Produccion", "Movimiento Interno", "Venta", "Otro"
        ])
        self.combo_motivo_egreso.pack(fill="x")
        
        # Observaciones
        obs_frame = tk.Frame(row6, bg=Colors.BG_CARD)
        obs_frame.pack(fill="x", pady=(15, 0))
        tk.Label(obs_frame, text="Observaciones (Opcional)", font=("Segoe UI", 11, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        self.entry_observaciones_egreso = ModernEntry(obs_frame, placeholder="Observaciones adicionales")
        self.entry_observaciones_egreso.pack(fill="x")
        
        # Botón de acción
        btn_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        btn_frame.pack(fill="x", pady=(20, 0))
        
        ModernButton(btn_frame, text="🗑️ Limpiar Formulario", style="secondary", 
                    command=self.limpiar_formulario_egreso).pack(side="left")
        ModernButton(btn_frame, text="📤 Procesar Egreso", style="warning", 
                    command=self.procesar_egreso).pack(side="right")
    
    def create_stock_frame(self):
        """Crear frame de stock con tabla moderna"""
        self.frame_stock = tk.Frame(self.content_frame, bg=Colors.BG_PRIMARY)
        
        # Título de la sección
        title_frame = tk.Frame(self.frame_stock, bg=Colors.BG_PRIMARY)
        title_frame.pack(fill="x", pady=(0, 20))
        
        section_title = tk.Label(
            title_frame,
            text="📊 Control de Stock",
            font=("Segoe UI", 20, "bold"),
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_PRIMARY
        )
        section_title.pack(side="left")
        
        # Estadísticas rápidas
        stats_frame = tk.Frame(title_frame, bg=Colors.BG_PRIMARY)
        stats_frame.pack(side="right")
        
        self.create_stats_cards(self.frame_stock)
        
        # Leyenda de colores
        self.create_color_legend(self.frame_stock)
        
        # Tabla de stock
        table_card = ModernCard(self.frame_stock, title="Inventario Actual")
        table_card.pack(fill="both", expand=True)
        
        self.create_stock_table(table_card.card_frame)
    
    def create_stats_cards(self, parent):
        """Crear tarjetas de estadísticas"""
        stats_container = tk.Frame(parent, bg=Colors.BG_PRIMARY)
        stats_container.pack(fill="x", pady=(0, 20))
        
        # Tarjeta 1: Total Items
        stat1 = tk.Frame(stats_container, bg=Colors.SUCCESS, height=80)
        stat1.pack(side="left", fill="x", expand=True, padx=(0, 10))
        stat1.pack_propagate(False)
        
        tk.Label(stat1, text="📦 Total Items", font=("Segoe UI", 12, "bold"), 
                bg=Colors.SUCCESS, fg=Colors.TEXT_WHITE).pack(pady=(10, 0))
        self.label_total_items = tk.Label(stat1, text="0", font=("Segoe UI", 20, "bold"), 
                                         bg=Colors.SUCCESS, fg=Colors.TEXT_WHITE)
        self.label_total_items.pack()
        
        # Tarjeta 2: Total Cajas
        stat2 = tk.Frame(stats_container, bg=Colors.WARNING, height=80)
        stat2.pack(side="left", fill="x", expand=True, padx=(5, 5))
        stat2.pack_propagate(False)
        
        tk.Label(stat2, text="📦 Total Cajas", font=("Segoe UI", 12, "bold"), 
                bg=Colors.WARNING, fg=Colors.TEXT_WHITE).pack(pady=(10, 0))
        self.label_total_cajas = tk.Label(stat2, text="0", font=("Segoe UI", 20, "bold"), 
                                         bg=Colors.WARNING, fg=Colors.TEXT_WHITE)
        self.label_total_cajas.pack()
        
        # Tarjeta 3: Total Conos
        stat3 = tk.Frame(stats_container, bg=Colors.ACCENT, height=80)
        stat3.pack(side="left", fill="x", expand=True, padx=(10, 0))
        stat3.pack_propagate(False)
        
        tk.Label(stat3, text="🎯 Total Conos", font=("Segoe UI", 12, "bold"), 
                bg=Colors.ACCENT, fg=Colors.TEXT_WHITE).pack(pady=(10, 0))
        self.label_total_conos = tk.Label(stat3, text="0", font=("Segoe UI", 20, "bold"), 
                                         bg=Colors.ACCENT, fg=Colors.TEXT_WHITE)
        self.label_total_conos.pack()
    
    def create_color_legend(self, parent):
        """Crear leyenda de colores para los umbrales de stock"""
        legend_frame = tk.Frame(parent, bg=Colors.BG_PRIMARY)
        legend_frame.pack(fill="x", pady=(0, 15))
        
        # Título de la leyenda
        legend_title = tk.Label(legend_frame, text="Indicadores de Stock:",
                               font=("Segoe UI", 11, "bold"), bg=Colors.BG_PRIMARY, fg=Colors.TEXT_PRIMARY)
        legend_title.pack(side="left", padx=(0, 20))
        
        # Contenedor de indicadores
        indicators_frame = tk.Frame(legend_frame, bg=Colors.BG_PRIMARY)
        indicators_frame.pack(side="left")
        
        # Indicadores de color con símbolos simples
        indicators = [
            ("● AGOTADO", "#ffcdd2", "#d32f2f"),
            ("● STOCK BAJO", "#ffebee", "#c62828"),
            ("● PRECAUCION", "#fff8e1", "#f57f17"),
            ("● STOCK BUENO", "#e8f5e8", "#2e7d32")
        ]
        
        for i, (texto, bg_color, fg_color) in enumerate(indicators):
            indicator = tk.Frame(indicators_frame, bg=bg_color, relief="solid", bd=1)
            indicator.pack(side="left", padx=(0, 15))
            
            label = tk.Label(indicator, text=texto, font=("Segoe UI", 9, "bold"),
                           bg=bg_color, fg=fg_color, padx=10, pady=5)
            label.pack()
    
    def create_stock_table(self, parent):
        """Crear tabla de stock moderna"""
        # Frame para la tabla con scroll
        table_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        table_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # Configurar Treeview con estilo moderno
        style = ttk.Style()
        style.configure("Modern.Treeview", 
                       background=Colors.BG_CARD,
                       foreground=Colors.TEXT_PRIMARY,
                       rowheight=35,
                       fieldbackground=Colors.BG_CARD,
                       font=("Segoe UI", 10))
        style.configure("Modern.Treeview.Heading",
                       background=Colors.PRIMARY,
                       foreground=Colors.TEXT_WHITE,
                       font=("Segoe UI", 11, "bold"))
        
        columnas = ["Lote", "Tipo", "Título", "Característica", "Color", "Formato", "Ubicación",
                   "Cajas", "Kg/Caja", "Conos/Caja", "Pallets", "Kg/Pallet", "Conos/Pallet"]
        
        self.tree_stock = ttk.Treeview(table_frame, columns=columnas, show="headings", 
                                      style="Modern.Treeview", height=15)
        
        # Configurar columnas
        for col in columnas:
            self.tree_stock.heading(col, text=col)
            self.tree_stock.column(col, width=100, anchor="center")
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_stock.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree_stock.xview)
        self.tree_stock.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        # Pack scrollbars y treeview
        self.tree_stock.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")
        
        # Solo botón de actualizar (simple y limpio)
        buttons_container = tk.Frame(parent, bg="#f8f9fa")
        buttons_container.pack(fill="x", pady=(20, 0))
        
        self.btn_actualizar = tk.Button(buttons_container, 
                                 text="🔄 Actualizar Tabla", 
                                 font=("Segoe UI", 12, "bold"),
                                 bg="#1B365D",
                                 fg="white",
                                 bd=0,
                                 relief="flat",
                                 cursor="hand2",
                                 padx=30,
                                 pady=15,
                                 command=self.actualizar_tabla_stock)
        self.btn_actualizar.pack(side="right")
        
        # Eventos para interacciones
        self.tree_stock.bind("<Double-1>", self.on_double_click)  # Doble click para modificar
        self.tree_stock.bind("<Button-3>", self.on_right_click)   # Click derecho para menú
    
    def create_reportes_frame(self):
        """Crear frame de reportes"""
        self.frame_reportes = tk.Frame(self.content_frame, bg=Colors.BG_PRIMARY)
        
        # Título de la sección
        title_frame = tk.Frame(self.frame_reportes, bg=Colors.BG_PRIMARY)
        title_frame.pack(fill="x", pady=(0, 20))
        
        section_title = tk.Label(
            title_frame,
            text="📈 Reportes y Análisis",
            font=("Segoe UI", 20, "bold"),
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_PRIMARY
        )
        section_title.pack(side="left")
        
        # Contenido de reportes
        reports_card = ModernCard(self.frame_reportes, title="Informes Disponibles")
        reports_card.pack(fill="both", expand=True)
        
        reports_grid = tk.Frame(reports_card.card_frame, bg=Colors.BG_CARD)
        reports_grid.pack(fill="both", expand=True)
        
        # Botones de reportes
        btn_row1 = tk.Frame(reports_grid, bg=Colors.BG_CARD)
        btn_row1.pack(fill="x", pady=10)
        
        ModernButton(btn_row1, text="📊 Reporte de Stock Actual", style="primary", 
                    command=self.generar_reporte_stock).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ModernButton(btn_row1, text="📈 Historial de Movimientos", style="secondary", 
                    command=self.generar_reporte_movimientos).pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        btn_row2 = tk.Frame(reports_grid, bg=Colors.BG_CARD)
        btn_row2.pack(fill="x", pady=10)
        
        ModernButton(btn_row2, text="💾 Exportar a Excel", style="success", 
                    command=self.exportar_excel).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ModernButton(btn_row2, text="📋 Reporte por Tipo", style="warning", 
                    command=self.generar_reporte_por_tipo).pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        btn_row3 = tk.Frame(reports_grid, bg=Colors.BG_CARD)
        btn_row3.pack(fill="x", pady=10)
        
        ModernButton(btn_row3, text="⚠️ Stock Bajo", style="danger", 
                    command=self.generar_reporte_stock_bajo).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ModernButton(btn_row3, text="⚙️ Configurar Umbrales", style="secondary", 
                    command=self.configurar_umbrales_stock).pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        btn_row4 = tk.Frame(reports_grid, bg=Colors.BG_CARD)
        btn_row4.pack(fill="x", pady=10)
        
        ModernButton(btn_row4, text="📋 Ver Umbrales Actuales", style="primary", 
                    command=self.mostrar_umbrales_actuales).pack(fill="x")
        
        # Área de resultados
        self.create_results_area(reports_card.card_frame)
    
    def change_view(self, view_name):
        """Cambiar entre las diferentes vistas"""
        # Ocultar todas las vistas
        for frame in [self.frame_ingreso, self.frame_egreso, self.frame_stock, self.frame_reportes]:
            frame.pack_forget()
        
        # Actualizar botones del sidebar
        for key, btn in self.sidebar_buttons.items():
            btn.set_active(key == view_name)
        
        self.current_view = view_name
        
        # Mostrar la vista seleccionada
        if view_name == "ingreso":
            self.mostrar_ingreso()
        elif view_name == "egreso":
            self.mostrar_egreso()
        elif view_name == "stock":
            self.mostrar_stock()
        elif view_name == "reportes":
            self.mostrar_reportes()
    
    def mostrar_ingreso(self):
        """Mostrar vista de ingreso"""
        self.frame_ingreso.pack(fill="both", expand=True)
        self.show_status_message("", "")
    
    def mostrar_egreso(self):
        """Mostrar vista de egreso"""
        self.frame_egreso.pack(fill="both", expand=True)
        self.show_status_message("", "")
    
    def mostrar_stock(self):
        """Mostrar vista de stock"""
        self.frame_stock.pack(fill="both", expand=True)
        self.actualizar_tabla_stock()
        self.show_status_message("", "")
    
    def mostrar_reportes(self):
        """Mostrar vista de reportes"""
        self.frame_reportes.pack(fill="both", expand=True)
        self.show_status_message("", "")
    
    def show_status_message(self, message, status_type="info"):
        """Mostrar mensaje de estado"""
        # Implementar sistema de notificaciones toast
        pass
    
    # === Funciones de lógica (mantenemos las originales) ===
    
    def cargar_stock(self):
        """Cargar stock desde JSON"""
        if os.path.exists("stock.json"):
            with open("stock.json", "r", encoding="utf-8") as f:
                return json.load(f)
        return []
    
    def guardar_stock(self):
        """Guardar stock a JSON"""
        with open("stock.json", "w", encoding="utf-8") as f:
            json.dump(self.stock, f, ensure_ascii=False, indent=2)
    
    def obtener_titulos(self, tipo_hilado):
        """Obtener títulos disponibles para un tipo de hilado"""
        hilado = self.catalogo_de_hilos.get(tipo_hilado)
        if hilado is None:
            return []
        if isinstance(hilado, dict):
            return list(hilado.keys())
        if isinstance(hilado, list):
            return hilado
        return []
    
    def obtener_caracteristicas(self, tipo_hilado, titulo):
        """Obtener características disponibles"""
        hilado = self.catalogo_de_hilos.get(tipo_hilado)
        if hilado is None:
            return []
        if tipo_hilado == "Melange":
            porcentajes = hilado.get(titulo, {}).get("Porcentaje", [])
            return porcentajes
        if isinstance(hilado, dict):
            return hilado.get(titulo, {}).get("caracteristica", [])
        return []
    
    def actualizar_parametros_formato(self, event):
        """Actualizar parámetros según formato seleccionado"""
        formato = self.combo_formato_ingreso.get()
        if formato == "cajas":
            self.card_cajas.pack(fill="x", pady=(0, 20))
            self.card_pallets.pack_forget()
        elif formato == "Palletizado":
            self.card_pallets.pack(fill="x", pady=(0, 20))
            self.card_cajas.pack_forget()
        else:
            self.card_cajas.pack_forget()
            self.card_pallets.pack_forget()
    
    def actualizar_titulos_ingreso(self, event):
        """Actualizar títulos según tipo seleccionado"""
        tipo_seleccionado = self.combo_tipo_ingreso.get()
        titulos = self.obtener_titulos(tipo_seleccionado)
        self.combo_titulo_ingreso.configure(values=titulos)
        self.combo_titulo_ingreso.set('')
        self.combo_caracteristica_ingreso.configure(values=[])
        self.combo_caracteristica_ingreso.set('')
    
    def actualizar_caracteristicas_ingreso(self, event):
        """Actualizar características según título seleccionado"""
        tipo_seleccionado = self.combo_tipo_ingreso.get()
        titulo_seleccionado = self.combo_titulo_ingreso.get()
        caracteristicas = self.obtener_caracteristicas(tipo_seleccionado, titulo_seleccionado)
        
        if tipo_seleccionado == "Melange":
            self.label_caracteristica_ingreso.config(text="Porcentaje")
        else:
            self.label_caracteristica_ingreso.config(text="Característica")
        
        self.combo_caracteristica_ingreso.configure(values=caracteristicas)
        self.combo_caracteristica_ingreso.set('')
    
    def agregar_a_stock(self):
        """Agregar item al stock"""
        try:
            tipo = self.combo_tipo_ingreso.get()
            titulo = self.combo_titulo_ingreso.get()
            caracteristica = self.combo_caracteristica_ingreso.get()
            color = self.combo_color_ingreso.get()
            formato = self.combo_formato_ingreso.get()
            lote = self.entry_lote.get()
            ubicacion = self.combo_ubicacion_ingreso.get()
            
            if not all([tipo, titulo, caracteristica, color, formato, lote, ubicacion]):
                messagebox.showerror("Error", "Complete todos los campos obligatorios incluyendo la ubicación.")
                return
            
            item = {
                "tipo": tipo,
                "titulo": titulo,
                "caracteristica": caracteristica,
                "color": color,
                "formato": formato,
                "lote": lote,
                "ubicacion": ubicacion,
                "fecha_ingreso": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            if formato == "cajas":
                item.update({
                    "Cantidad de cajas": self.entry_cajas.get(),
                    "Cantidad de kilos por caja": self.entry_kilos_caja.get(),
                    "Cantidad de conos por caja": self.entry_conos_caja.get(),
                    "Descripcion del cono": self.entry_desc_caja.get()
                })
            elif formato == "Palletizado":
                item.update({
                    "Cantidad de pallets": self.entry_pallets.get(),
                    "Cantidad de kilos por pallet": self.entry_kilos_pallet.get(),
                    "Cantidad de conos por pallet": self.entry_conos_pallet.get(),
                    "Descripcion del cono": self.entry_desc_pallet.get()
                })
            
            # Verificar si ya existe y sumar cantidades
            for s in self.stock:
                if (s["tipo"] == tipo and s["titulo"] == titulo and 
                    s["caracteristica"] == caracteristica and s["color"] == color and 
                    s["formato"] == formato and s["lote"] == lote and 
                    s.get("ubicacion", "") == ubicacion):
                    
                    if formato == "cajas":
                        s["Cantidad de cajas"] = str(float(s.get("Cantidad de cajas", "0")) + 
                                                   float(item.get("Cantidad de cajas", "0")))
                    elif formato == "Palletizado":
                        s["Cantidad de pallets"] = str(float(s.get("Cantidad de pallets", "0")) + 
                                                     float(item.get("Cantidad de pallets", "0")))
                    
                    self.guardar_stock()
                    self.actualizar_tabla_stock()
                    messagebox.showinfo("Éxito", "¡Material agregado exitosamente!")
                    
                    if messagebox.askyesno("Continuar", "¿Desea agregar más del mismo material?"):
                        self.limpiar_campos_cantidad()
                    else:
                        self.limpiar_formulario_ingreso()
                    return
            
            # Si no existe, agregar nuevo
            self.stock.append(item)
            self.guardar_stock()
            self.actualizar_tabla_stock()
            messagebox.showinfo("Éxito", "¡Material agregado exitosamente!")
            
            if messagebox.askyesno("Continuar", "¿Desea agregar más material?"):
                self.limpiar_campos_cantidad()
            else:
                self.limpiar_formulario_ingreso()
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al agregar material: {str(e)}")
    
    def limpiar_campos_cantidad(self):
        """Limpiar solo campos de cantidad"""
        self.entry_cajas.set("")
        self.entry_kilos_caja.set("")
        self.entry_conos_caja.set("")
        self.entry_desc_caja.set("")
        self.entry_pallets.set("")
        self.entry_kilos_pallet.set("")
        self.entry_conos_pallet.set("")
        self.entry_desc_pallet.set("")
    
    def limpiar_formulario_ingreso(self):
        """Limpiar todo el formulario de ingreso"""
        self.combo_tipo_ingreso.set('')
        self.combo_titulo_ingreso.set('')
        self.combo_caracteristica_ingreso.set('')
        self.combo_color_ingreso.set('')
        self.combo_formato_ingreso.set('')
        self.entry_lote.set("")
        self.combo_ubicacion_ingreso.set('')
        self.limpiar_campos_cantidad()
    
    def actualizar_tabla_stock(self):
        """Actualizar la tabla de stock con colores según umbrales"""
        # Limpiar tabla
        for row in self.tree_stock.get_children():
            self.tree_stock.delete(row)
        
        # Configurar tags para colores
        self.tree_stock.tag_configure("stock_bajo", background="#ffebee", foreground="#c62828")      # Rojo claro
        self.tree_stock.tag_configure("stock_medio", background="#fff8e1", foreground="#f57f17")     # Amarillo claro  
        self.tree_stock.tag_configure("stock_bueno", background="#e8f5e8", foreground="#2e7d32")     # Verde claro
        self.tree_stock.tag_configure("stock_agotado", background="#ffcdd2", foreground="#d32f2f")   # Rojo más intenso
        
        # Agregar items con colores según umbrales
        for item in self.stock:
            valores = [
                item.get("lote", ""),
                item.get("tipo", ""),
                item.get("titulo", ""),
                item.get("caracteristica", ""),
                item.get("color", ""),
                item.get("formato", ""),
                item.get("ubicacion", "Sin ubicación"),
                item.get("Cantidad de cajas", ""),
                item.get("Cantidad de kilos por caja", ""),
                item.get("Cantidad de conos por caja", ""),
                item.get("Cantidad de pallets", ""),
                item.get("Cantidad de kilos por pallet", ""),
                item.get("Cantidad de conos por pallet", "")
            ]
            
            # Determinar color según umbral
            color_tag = self.obtener_color_stock(item)
            
            # Insertar con el tag de color correspondiente
            item_id = self.tree_stock.insert("", tk.END, values=valores, tags=(color_tag,))
        
        # Actualizar estadísticas
        self.actualizar_estadisticas()
    
    def obtener_color_stock(self, item):
        """Determinar el color del item según los umbrales"""
        tipo_hilo = item.get("tipo", "")
        formato = item.get("formato", "")
        
        # Obtener umbral específico para este tipo de hilo y formato
        umbral = self.umbrales_stock_bajo.get(tipo_hilo, {}).get(formato, 0)
        
        if umbral == 0:
            return "stock_bueno"  # Si no hay umbral definido, mostrar en verde
        
        try:
            if formato == "cajas":
                cantidad_actual = float(item.get("Cantidad de cajas", 0))
            elif formato == "Palletizado":
                cantidad_actual = float(item.get("Cantidad de pallets", 0))
            else:
                return "stock_bueno"
            
            # Determinar color según cantidad vs umbral
            if cantidad_actual == 0:
                return "stock_agotado"  # Rojo intenso para agotado
            elif cantidad_actual <= umbral:
                return "stock_bajo"     # Rojo para stock bajo
            elif cantidad_actual <= umbral * 1.5:
                return "stock_medio"    # Amarillo para stock medio (50% por encima del umbral)
            else:
                return "stock_bueno"    # Verde para stock bueno
                
        except (ValueError, TypeError):
            return "stock_bueno"  # En caso de error, mostrar en verde
    
    def actualizar_estadisticas(self):
        """Actualizar las tarjetas de estadísticas"""
        total_items = len(self.stock)
        total_cajas = 0
        total_conos = 0
        
        for item in self.stock:
            try:
                total_cajas += float(item.get("Cantidad de cajas", 0))
            except (ValueError, TypeError):
                pass
            
            try:
                total_conos += float(item.get("Cantidad de conos por caja", 0)) * float(item.get("Cantidad de cajas", 1))
            except (ValueError, TypeError):
                pass
            
            try:
                total_conos += float(item.get("Cantidad de conos por pallet", 0)) * float(item.get("Cantidad de pallets", 1))
            except (ValueError, TypeError):
                pass
        
        self.label_total_items.config(text=str(total_items))
        self.label_total_cajas.config(text=f"{total_cajas:.0f}")
        self.label_total_conos.config(text=f"{total_conos:.0f}")
    
    def eliminar_stock_seleccionado(self):
        """Eliminar item seleccionado del stock"""
        seleccionado = self.tree_stock.selection()
        if not seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un item para eliminar.")
            return
        
        # Obtener información del item para confirmación
        idx = self.tree_stock.index(seleccionado[0])
        item = self.stock[idx]
        
        mensaje_confirmacion = (f"¿Está seguro de eliminar este item?\n\n"
                              f"Tipo: {item.get('tipo', '')}\n"
                              f"Título: {item.get('titulo', '')}\n"
                              f"Lote: {item.get('lote', '')}\n"
                              f"Ubicación: {item.get('ubicacion', 'Sin ubicación')}")
        
        if messagebox.askyesno("Confirmar Eliminación", mensaje_confirmacion):
            del self.stock[idx]
            self.guardar_stock()
            self.actualizar_tabla_stock()
            messagebox.showinfo("Éxito", "Item eliminado correctamente.")
    
    def modificar_stock_seleccionado(self):
        """Modificar item seleccionado del stock"""
        seleccionado = self.tree_stock.selection()
        if not seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un item para modificar.")
            return
        
        idx = self.tree_stock.index(seleccionado[0])
        item = self.stock[idx]
        
        # Crear ventana de modificación más profesional
        modify_window = tk.Toplevel(self.root)
        modify_window.title("Modificar Cantidad")
        modify_window.geometry("400x300")
        modify_window.configure(bg=Colors.BG_PRIMARY)
        modify_window.transient(self.root)
        modify_window.grab_set()
        modify_window.resizable(False, False)
        
        # Centrar ventana
        modify_window.update_idletasks()
        x = (modify_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (modify_window.winfo_screenheight() // 2) - (300 // 2)
        modify_window.geometry(f"400x300+{x}+{y}")
        
        # Título
        title_frame = tk.Frame(modify_window, bg=Colors.PRIMARY, height=50)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="✏️ Modificar Cantidad",
                              font=("Segoe UI", 14, "bold"), bg=Colors.PRIMARY, fg=Colors.TEXT_WHITE)
        title_label.pack(pady=12)
        
        # Contenido
        content_frame = tk.Frame(modify_window, bg=Colors.BG_PRIMARY)
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Información del item
        info_frame = tk.Frame(content_frame, bg=Colors.BG_CARD, relief="solid", bd=1)
        info_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(info_frame, text="Item a Modificar", font=("Segoe UI", 12, "bold"),
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(pady=(10, 5))
        
        info_text = f"{item.get('tipo', '')} - {item.get('titulo', '')} - {item.get('lote', '')}\nUbicación: {item.get('ubicacion', 'Sin ubicación')}"
        tk.Label(info_frame, text=info_text, font=("Segoe UI", 10),
                bg=Colors.BG_CARD, fg=Colors.TEXT_MUTED, justify="center").pack(pady=(0, 10))
        
        # Campo de entrada
        entry_frame = tk.Frame(content_frame, bg=Colors.BG_PRIMARY)
        entry_frame.pack(fill="x", pady=(0, 20))
        
        formato = item.get("formato", "")
        if formato == "cajas":
            cantidad_actual = item.get("Cantidad de cajas", "0")
            label_text = "Nueva cantidad de cajas:"
            cantidad_key = "Cantidad de cajas"
        elif formato == "Palletizado":
            cantidad_actual = item.get("Cantidad de pallets", "0")
            label_text = "Nueva cantidad de pallets:"
            cantidad_key = "Cantidad de pallets"
        else:
            cantidad_actual = "0"
            label_text = "Nueva cantidad:"
            cantidad_key = "cantidad"
        
        tk.Label(entry_frame, text=label_text, font=("Segoe UI", 11, "bold"),
                bg=Colors.BG_PRIMARY, fg=Colors.TEXT_PRIMARY).pack(anchor="w", pady=(0, 5))
        
        tk.Label(entry_frame, text=f"Cantidad actual: {cantidad_actual}", font=("Segoe UI", 10),
                bg=Colors.BG_PRIMARY, fg=Colors.TEXT_MUTED).pack(anchor="w", pady=(0, 10))
        
        cantidad_entry = tk.Entry(entry_frame, font=("Segoe UI", 12), justify="center",
                                 bg="#ffffff", fg=Colors.TEXT_PRIMARY, relief="solid", bd=1)
        cantidad_entry.pack(fill="x")
        cantidad_entry.insert(0, cantidad_actual)
        cantidad_entry.select_range(0, tk.END)
        cantidad_entry.focus()
        
        # Botones
        buttons_frame = tk.Frame(content_frame, bg=Colors.BG_PRIMARY)
        buttons_frame.pack(fill="x", pady=(20, 0))
        
        def guardar_cambios():
            try:
                nueva_cantidad = cantidad_entry.get().strip()
                if not nueva_cantidad:
                    messagebox.showerror("Error", "Ingrese una cantidad válida")
                    return
                
                # Validar que sea un número
                float(nueva_cantidad)
                
                item[cantidad_key] = nueva_cantidad
                self.guardar_stock()
                self.actualizar_tabla_stock()
                modify_window.destroy()
                messagebox.showinfo("Éxito", "Item modificado correctamente.")
                
            except ValueError:
                messagebox.showerror("Error", "Ingrese un valor numérico válido")
            except Exception as e:
                messagebox.showerror("Error", f"Error al modificar: {str(e)}")
        
        tk.Button(buttons_frame, text="❌ Cancelar",
                 font=("Segoe UI", 11, "bold"), bg=Colors.ERROR, fg=Colors.TEXT_WHITE,
                 bd=0, relief="flat", cursor="hand2", padx=20, pady=10,
                 command=modify_window.destroy).pack(side="right", padx=(10, 0))
        
        tk.Button(buttons_frame, text="💾 Guardar",
                 font=("Segoe UI", 11, "bold"), bg=Colors.SUCCESS, fg=Colors.TEXT_WHITE,
                 bd=0, relief="flat", cursor="hand2", padx=20, pady=10,
                 command=guardar_cambios).pack(side="right")
        
        # Bind Enter para guardar
        cantidad_entry.bind("<Return>", lambda e: guardar_cambios())
    
    def on_double_click(self, event):
        """Modificar item con doble click"""
        seleccionado = self.tree_stock.selection()
        if not seleccionado:
            return
        
        # Llamar a la función de modificar existente
        self.modificar_stock_seleccionado()
    
    def on_right_click(self, event):
        """Mostrar menú contextual con click derecho"""
        # Identificar el item clickeado
        item_id = self.tree_stock.identify_row(event.y)
        if not item_id:
            return
        
        # Seleccionar el item clickeado
        self.tree_stock.selection_set(item_id)
        self.tree_stock.focus(item_id)
        
        # Obtener información del item
        idx = self.tree_stock.index(item_id)
        if idx >= len(self.stock):
            return
        
        item = self.stock[idx]
        tipo = item.get("tipo", "")
        lote = item.get("lote", "")
        
        # Crear menú contextual
        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(
            label=f"🗑️ Eliminar {tipo} - {lote}", 
            command=self.eliminar_stock_seleccionado,
            background="#ffebee",
            foreground="#c62828"
        )
        context_menu.add_separator()
        context_menu.add_command(
            label="❌ Cancelar", 
            command=lambda: context_menu.destroy()
        )
        
        # Mostrar menú en la posición del cursor
        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()
    
    def run(self):
        """Ejecutar la aplicación"""
        self.root.mainloop()

    # === Funciones de egreso ===
    
    def actualizar_titulos_egreso(self, event):
        """Actualizar títulos según tipo seleccionado en egreso"""
        tipo_seleccionado = self.combo_tipo_egreso.get()
        titulos = self.obtener_titulos(tipo_seleccionado)
        self.combo_titulo_egreso.configure(values=titulos)
        self.combo_titulo_egreso.set('')
        self.combo_caracteristica_egreso.configure(values=[])
        self.combo_caracteristica_egreso.set('')
        self.combo_formato_egreso.configure(values=[])
        self.combo_formato_egreso.set('')
        self.combo_lote_egreso.configure(values=[])
        self.combo_lote_egreso.set('')
        self.entry_stock_disponible.set("")
    
    def actualizar_caracteristicas_egreso(self, event):
        """Actualizar características según título seleccionado en egreso"""
        tipo_seleccionado = self.combo_tipo_egreso.get()
        titulo_seleccionado = self.combo_titulo_egreso.get()
        caracteristicas = self.obtener_caracteristicas(tipo_seleccionado, titulo_seleccionado)
        
        if tipo_seleccionado == "Melange":
            self.label_caracteristica_egreso.config(text="Porcentaje")
        else:
            self.label_caracteristica_egreso.config(text="Característica")
        
        self.combo_caracteristica_egreso.configure(values=caracteristicas)
        self.combo_caracteristica_egreso.set('')
        self.combo_formato_egreso.configure(values=[])
        self.combo_formato_egreso.set('')
        self.combo_lote_egreso.configure(values=[])
        self.combo_lote_egreso.set('')
        self.entry_stock_disponible.set("")
    
    def actualizar_formato_egreso(self, event):
        """Actualizar formatos y ubicaciones disponibles según selección"""
        tipo = self.combo_tipo_egreso.get()
        titulo = self.combo_titulo_egreso.get()
        caracteristica = self.combo_caracteristica_egreso.get()
        color = self.combo_color_egreso.get()
        
        if not all([tipo, titulo, caracteristica, color]):
            return
        
        formatos_disponibles = set()
        ubicaciones_disponibles = set()
        
        for item in self.stock:
            if (item["tipo"] == tipo and item["titulo"] == titulo and 
                item["caracteristica"] == caracteristica and item["color"] == color):
                formatos_disponibles.add(item["formato"])
                ubicaciones_disponibles.add(item.get("ubicacion", "Sin ubicación"))
        
        self.combo_formato_egreso.configure(values=list(formatos_disponibles))
        self.combo_formato_egreso.set('')
        
        self.combo_ubicacion_egreso.configure(values=list(ubicaciones_disponibles))
        self.combo_ubicacion_egreso.set('')
        
        self.combo_lote_egreso.configure(values=[])
        self.combo_lote_egreso.set('')
        self.entry_stock_disponible.set("")
    
    def actualizar_lotes_egreso(self, event):
        """Actualizar lotes disponibles según selección incluyendo ubicación"""
        tipo = self.combo_tipo_egreso.get()
        titulo = self.combo_titulo_egreso.get()
        caracteristica = self.combo_caracteristica_egreso.get()
        color = self.combo_color_egreso.get()
        formato = self.combo_formato_egreso.get()
        ubicacion = self.combo_ubicacion_egreso.get()
        
        if not all([tipo, titulo, caracteristica, color]):
            return
        
        lotes_disponibles = []
        for item in self.stock:
            # Filtrar por ubicación si está seleccionada
            ubicacion_match = True
            if ubicacion and ubicacion != "":
                ubicacion_match = item.get("ubicacion", "") == ubicacion
            
            if (item["tipo"] == tipo and item["titulo"] == titulo and 
                item["caracteristica"] == caracteristica and item["color"] == color and
                ubicacion_match):
                
                # Si hay formato seleccionado, también filtrar por formato
                if formato and formato != "":
                    if item["formato"] != formato:
                        continue
                
                # Solo agregar lotes que tengan stock disponible
                cantidad_key = "Cantidad de cajas" if item["formato"] == "cajas" else "Cantidad de pallets"
                try:
                    cantidad = float(item.get(cantidad_key, "0"))
                    if cantidad > 0:
                        lote_info = f"{item['lote']} ({item['formato']})"
                        if lote_info not in lotes_disponibles:
                            lotes_disponibles.append(lote_info)
                except (ValueError, TypeError):
                    pass
        
        self.combo_lote_egreso.configure(values=lotes_disponibles)
        self.combo_lote_egreso.set('')
        self.entry_stock_disponible.set("")
    
    def actualizar_stock_disponible(self, event):
        """Mostrar stock disponible para el lote seleccionado"""
        tipo = self.combo_tipo_egreso.get()
        titulo = self.combo_titulo_egreso.get()
        caracteristica = self.combo_caracteristica_egreso.get()
        color = self.combo_color_egreso.get()
        formato = self.combo_formato_egreso.get()
        ubicacion = self.combo_ubicacion_egreso.get()
        lote_info = self.combo_lote_egreso.get()
        
        if not all([tipo, titulo, caracteristica, color, lote_info]):
            return
        
        # Extraer lote del string "lote (formato)"
        lote = lote_info.split(" (")[0] if " (" in lote_info else lote_info
        
        for item in self.stock:
            ubicacion_match = True
            if ubicacion:
                ubicacion_match = item.get("ubicacion", "") == ubicacion
            
            formato_match = True
            if formato:
                formato_match = item["formato"] == formato
            
            if (item["tipo"] == tipo and item["titulo"] == titulo and 
                item["caracteristica"] == caracteristica and item["color"] == color and 
                item["lote"] == lote and ubicacion_match and formato_match):
                
                cantidad_key = "Cantidad de cajas" if item["formato"] == "cajas" else "Cantidad de pallets"
                cantidad_disponible = item.get(cantidad_key, "0")
                
                # Configurar el campo como editable temporalmente
                self.entry_stock_disponible.entry.config(state="normal")
                info_stock = f"{cantidad_disponible} {item['formato']} en {item.get('ubicacion', 'Sin ubicación')}"
                self.entry_stock_disponible.set(info_stock)
                self.entry_stock_disponible.entry.config(state="readonly")
                break
    
    def procesar_egreso(self):
        """Procesar el egreso de material"""
        try:
            tipo = self.combo_tipo_egreso.get()
            titulo = self.combo_titulo_egreso.get()
            caracteristica = self.combo_caracteristica_egreso.get()
            color = self.combo_color_egreso.get()
            formato = self.combo_formato_egreso.get()
            lote = self.combo_lote_egreso.get()
            cantidad_str = self.entry_cantidad_egreso.get()
            motivo = self.combo_motivo_egreso.get()
            observaciones = self.entry_observaciones_egreso.get()
            
            if not all([tipo, titulo, caracteristica, color, formato, lote, cantidad_str, motivo]):
                messagebox.showerror("Error", "Complete todos los campos obligatorios.")
                return
            
            try:
                cantidad_egreso = float(cantidad_str)
                if cantidad_egreso <= 0:
                    raise ValueError("La cantidad debe ser mayor a 0")
            except ValueError:
                messagebox.showerror("Error", "Ingrese una cantidad válida mayor a 0.")
                return
            
            # Buscar el item en stock
            item_encontrado = None
            for i, item in enumerate(self.stock):
                if (item["tipo"] == tipo and item["titulo"] == titulo and 
                    item["caracteristica"] == caracteristica and item["color"] == color and 
                    item["formato"] == formato and item["lote"] == lote):
                    item_encontrado = (i, item)
                    break
            
            if not item_encontrado:
                messagebox.showerror("Error", "No se encontró el material en stock.")
                return
            
            idx, item = item_encontrado
            cantidad_key = "Cantidad de cajas" if formato == "cajas" else "Cantidad de pallets"
            cantidad_actual = float(item.get(cantidad_key, "0"))
            
            if cantidad_egreso > cantidad_actual:
                messagebox.showerror("Error", f"No hay suficiente stock. Disponible: {cantidad_actual}")
                return
            
            # Confirmar egreso
            mensaje_confirmacion = (f"¿Confirma el egreso de:\n\n"
                                  f"Tipo: {tipo}\n"
                                  f"Título: {titulo}\n"
                                  f"Característica: {caracteristica}\n"
                                  f"Color: {color}\n"
                                  f"Formato: {formato}\n"
                                  f"Lote: {lote}\n"
                                  f"Cantidad: {cantidad_egreso} {formato}\n"
                                  f"Motivo: {motivo}")
            
            if not messagebox.askyesno("Confirmar Egreso", mensaje_confirmacion):
                return
            
            # Procesar egreso
            nueva_cantidad = cantidad_actual - cantidad_egreso
            
            if nueva_cantidad == 0:
                # Eliminar item si queda en 0
                del self.stock[idx]
            else:
                # Actualizar cantidad
                self.stock[idx][cantidad_key] = str(nueva_cantidad)
            
            # Registrar movimiento (opcional - podrías guardar en un archivo de historial)
            movimiento = {
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "tipo_movimiento": "Egreso",
                "material": f"{tipo} {titulo} {caracteristica} {color}",
                "lote": lote,
                "formato": formato,
                "cantidad": cantidad_egreso,
                "motivo": motivo,
                "observaciones": observaciones
            }
            self.registrar_movimiento(movimiento)
            
            # Guardar cambios
            self.guardar_stock()
            self.actualizar_tabla_stock()
            
            messagebox.showinfo("Éxito", "¡Egreso procesado exitosamente!")
            
            # Preguntar si desea procesar otro egreso
            if messagebox.askyesno("Continuar", "¿Desea procesar otro egreso?"):
                self.limpiar_formulario_egreso()
            else:
                self.change_view("stock")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar egreso: {str(e)}")
    
    def registrar_movimiento(self, movimiento):
        """Registrar movimiento en historial"""
        try:
            historial_file = "historial_movimientos.json"
            historial = []
            
            if os.path.exists(historial_file):
                with open(historial_file, "r", encoding="utf-8") as f:
                    historial = json.load(f)
            
            historial.append(movimiento)
            
            with open(historial_file, "w", encoding="utf-8") as f:
                json.dump(historial, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error al registrar movimiento: {e}")
    
    def limpiar_formulario_egreso(self):
        """Limpiar formulario de egreso"""
        self.combo_tipo_egreso.set('')
        self.combo_titulo_egreso.set('')
        self.combo_caracteristica_egreso.set('')
        self.combo_color_egreso.set('')
        self.combo_formato_egreso.set('')
        self.combo_ubicacion_egreso.set('')
        self.combo_lote_egreso.set('')
        self.entry_cantidad_egreso.set("")
        self.combo_motivo_egreso.set('')
        self.entry_observaciones_egreso.set("")
        self.entry_stock_disponible.set("")
    
    # === Funciones de reportes ===
    
    def create_results_area(self, parent):
        """Crear área para mostrar resultados de reportes"""
        results_frame = tk.Frame(parent, bg=Colors.BG_CARD)
        results_frame.pack(fill="both", expand=True, pady=(20, 0))
        
        tk.Label(results_frame, text="Área de Resultados", font=("Segoe UI", 14, "bold"), 
                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(pady=(0, 10))
        
        # Text widget para mostrar resultados
        self.text_resultados = tk.Text(
            results_frame,
            font=("Consolas", 10),
            bg=Colors.BG_SECONDARY,
            fg=Colors.TEXT_PRIMARY,
            wrap=tk.WORD,
            height=15
        )
        
        # Scrollbar para el text widget
        scroll_resultados = tk.Scrollbar(results_frame, orient="vertical", command=self.text_resultados.yview)
        self.text_resultados.configure(yscrollcommand=scroll_resultados.set)
        
        self.text_resultados.pack(side="left", fill="both", expand=True)
        scroll_resultados.pack(side="right", fill="y")
    
    def generar_reporte_stock(self):
        """Generar reporte de stock actual"""
        try:
            if not self.stock:
                self.mostrar_resultado("No hay datos en el stock para generar reporte.")
                return
            
            reporte = []
            reporte.append("=" * 80)
            reporte.append("REPORTE DE STOCK ACTUAL")
            reporte.append(f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            reporte.append("=" * 80)
            reporte.append("")
            
            # Resumen general
            total_items = len(self.stock)
            total_cajas = 0
            total_pallets = 0
            total_kilos = 0
            
            for item in self.stock:
                try:
                    if item.get("formato") == "cajas":
                        cajas = float(item.get("Cantidad de cajas", 0))
                        kilos_caja = float(item.get("Cantidad de kilos por caja", 0))
                        total_cajas += cajas
                        total_kilos += cajas * kilos_caja
                    elif item.get("formato") == "Palletizado":
                        pallets = float(item.get("Cantidad de pallets", 0))
                        kilos_pallet = float(item.get("Cantidad de kilos por pallet", 0))
                        total_pallets += pallets
                        total_kilos += pallets * kilos_pallet
                except (ValueError, TypeError):
                    pass
            
            reporte.append("RESUMEN GENERAL:")
            reporte.append(f"• Total de items diferentes: {total_items}")
            reporte.append(f"• Total de cajas: {total_cajas:.0f}")
            reporte.append(f"• Total de pallets: {total_pallets:.0f}")
            reporte.append(f"• Total de kilos aproximados: {total_kilos:.2f} kg")
            reporte.append("")
            reporte.append("DETALLE POR ITEM:")
            reporte.append("-" * 80)
            
            for i, item in enumerate(self.stock, 1):
                reporte.append(f"{i}. {item.get('tipo', '')} - {item.get('titulo', '')} - {item.get('caracteristica', '')}")
                reporte.append(f"   Color: {item.get('color', '')} | Lote: {item.get('lote', '')} | Formato: {item.get('formato', '')}")
                
                if item.get("formato") == "cajas":
                    reporte.append(f"   Cajas: {item.get('Cantidad de cajas', '0')} | "
                                 f"Kg/caja: {item.get('Cantidad de kilos por caja', '0')} | "
                                 f"Conos/caja: {item.get('Cantidad de conos por caja', '0')}")
                elif item.get("formato") == "Palletizado":
                    reporte.append(f"   Pallets: {item.get('Cantidad de pallets', '0')} | "
                                 f"Kg/pallet: {item.get('Cantidad de kilos por pallet', '0')} | "
                                 f"Conos/pallet: {item.get('Cantidad de conos por pallet', '0')}")
                
                if item.get('fecha_ingreso'):
                    reporte.append(f"   Fecha ingreso: {item.get('fecha_ingreso', '')}")
                reporte.append("")
            
            self.mostrar_resultado("\n".join(reporte))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")
    
    def generar_reporte_movimientos(self):
        """Generar reporte de historial de movimientos"""
        try:
            historial_file = "historial_movimientos.json"
            if not os.path.exists(historial_file):
                self.mostrar_resultado("No hay historial de movimientos disponible.")
                return
            
            with open(historial_file, "r", encoding="utf-8") as f:
                movimientos = json.load(f)
            
            if not movimientos:
                self.mostrar_resultado("No hay movimientos registrados.")
                return
            
            reporte = []
            reporte.append("=" * 80)
            reporte.append("HISTORIAL DE MOVIMIENTOS")
            reporte.append(f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            reporte.append("=" * 80)
            reporte.append("")
            reporte.append(f"Total de movimientos: {len(movimientos)}")
            reporte.append("")
            
            # Mostrar movimientos más recientes primero
            movimientos_ordenados = sorted(movimientos, key=lambda x: x.get('fecha', ''), reverse=True)
            
            for i, mov in enumerate(movimientos_ordenados, 1):
                reporte.append(f"{i}. [{mov.get('tipo_movimiento', 'N/A')}] {mov.get('fecha', 'N/A')}")
                reporte.append(f"   Material: {mov.get('material', 'N/A')}")
                reporte.append(f"   Lote: {mov.get('lote', 'N/A')} | Formato: {mov.get('formato', 'N/A')}")
                reporte.append(f"   Cantidad: {mov.get('cantidad', 'N/A')}")
                reporte.append(f"   Motivo: {mov.get('motivo', 'N/A')}")
                if mov.get('observaciones'):
                    reporte.append(f"   Observaciones: {mov.get('observaciones', '')}")
                reporte.append("")
            
            self.mostrar_resultado("\n".join(reporte))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte de movimientos: {str(e)}")
    
    def generar_reporte_por_tipo(self):
        """Generar reporte agrupado por tipo de hilado"""
        try:
            if not self.stock:
                self.mostrar_resultado("No hay datos en el stock para generar reporte.")
                return
            
            # Agrupar por tipo
            tipos = {}
            for item in self.stock:
                tipo = item.get('tipo', 'Sin tipo')
                if tipo not in tipos:
                    tipos[tipo] = []
                tipos[tipo].append(item)
            
            reporte = []
            reporte.append("=" * 80)
            reporte.append("REPORTE POR TIPO DE HILADO")
            reporte.append(f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            reporte.append("=" * 80)
            reporte.append("")
            
            for tipo, items in tipos.items():
                reporte.append(f"TIPO: {tipo.upper()}")
                reporte.append("-" * 40)
                reporte.append(f"Cantidad de lotes: {len(items)}")
                
                total_cajas_tipo = 0
                total_pallets_tipo = 0
                
                for item in items:
                    try:
                        if item.get("formato") == "cajas":
                            total_cajas_tipo += float(item.get("Cantidad de cajas", 0))
                        elif item.get("formato") == "Palletizado":
                            total_pallets_tipo += float(item.get("Cantidad de pallets", 0))
                    except (ValueError, TypeError):
                        pass
                
                reporte.append(f"Total cajas: {total_cajas_tipo:.0f}")
                reporte.append(f"Total pallets: {total_pallets_tipo:.0f}")
                reporte.append("")
                
                # Detalles por título
                titulos = {}
                for item in items:
                    titulo = item.get('titulo', 'Sin título')
                    if titulo not in titulos:
                        titulos[titulo] = 0
                    titulos[titulo] += 1
                
                reporte.append("Distribución por título:")
                for titulo, cantidad in titulos.items():
                    reporte.append(f"  • {titulo}: {cantidad} lotes")
                
                reporte.append("")
                reporte.append("")
            
            self.mostrar_resultado("\n".join(reporte))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte por tipo: {str(e)}")
    
    def generar_reporte_stock_bajo(self):
        """Generar reporte de items con stock bajo usando umbrales específicos por tipo de hilo"""
        try:
            if not self.stock:
                self.mostrar_resultado("No hay datos en el stock para generar reporte.")
                return
            
            items_stock_bajo = []
            
            for item in self.stock:
                tipo_hilo = item.get("tipo", "")
                formato = item.get("formato", "")
                
                # Obtener umbral específico para este tipo de hilo y formato
                umbral = self.umbrales_stock_bajo.get(tipo_hilo, {}).get(formato, 0)
                
                if umbral == 0:
                    continue  # Skip si no hay umbral definido
                
                es_stock_bajo = False
                cantidad_actual = 0
                
                if formato == "cajas":
                    try:
                        cantidad_actual = float(item.get("Cantidad de cajas", 0))
                        if cantidad_actual <= umbral:
                            es_stock_bajo = True
                    except (ValueError, TypeError):
                        pass
                elif formato == "Palletizado":
                    try:
                        cantidad_actual = float(item.get("Cantidad de pallets", 0))
                        if cantidad_actual <= umbral:
                            es_stock_bajo = True
                    except (ValueError, TypeError):
                        pass
                
                if es_stock_bajo:
                    items_stock_bajo.append((item, cantidad_actual, umbral))
            
            reporte = []
            reporte.append("=" * 80)
            reporte.append("REPORTE DE STOCK BAJO - UMBRALES ESPECÍFICOS POR TIPO")
            reporte.append(f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            reporte.append("=" * 80)
            reporte.append("")
            reporte.append("Umbrales configurados por tipo de hilo:")
            
            for tipo, umbrales in self.umbrales_stock_bajo.items():
                reporte.append(f"• {tipo}:")
                reporte.append(f"  - Cajas: {umbrales['cajas']} o menos")
                reporte.append(f"  - Pallets: {umbrales['Palletizado']} o menos")
            
            reporte.append("")
            
            if not items_stock_bajo:
                reporte.append("¡Excelente! No hay items con stock bajo según los umbrales configurados.")
            else:
                reporte.append(f"ATENCION: {len(items_stock_bajo)} items con stock bajo:")
                reporte.append("-" * 60)
                
                # Agrupar por tipo de hilo para mejor organización
                items_por_tipo = {}
                for item, cantidad, umbral in items_stock_bajo:
                    tipo = item.get('tipo', 'Sin tipo')
                    if tipo not in items_por_tipo:
                        items_por_tipo[tipo] = []
                    items_por_tipo[tipo].append((item, cantidad, umbral))
                
                for tipo, items in items_por_tipo.items():
                    reporte.append(f"\nTIPO: {tipo.upper()}:")
                    reporte.append("-" * 40)
                    
                    for i, (item, cantidad, umbral) in enumerate(items, 1):
                        reporte.append(f"  {i}. {item.get('titulo', '')} - {item.get('caracteristica', '')}")
                        reporte.append(f"     Color: {item.get('color', '')} | Lote: {item.get('lote', '')}")
                        reporte.append(f"     Stock actual: {cantidad} {item.get('formato', '')}")
                        reporte.append(f"     Umbral crítico: {umbral} {item.get('formato', '')}")
                        
                        # Calcular nivel de criticidad
                        if cantidad == 0:
                            criticidad = "AGOTADO"
                        elif cantidad <= umbral * 0.5:
                            criticidad = "CRITICO"
                        else:
                            criticidad = "BAJO"
                        
                        reporte.append(f"     Estado: {criticidad}")
                        reporte.append("")
            
            self.mostrar_resultado("\n".join(reporte))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar reporte de stock bajo: {str(e)}")
    
    def exportar_excel(self):
        """Exportar datos a Excel"""
        try:
            if not self.stock:
                messagebox.showwarning("Advertencia", "No hay datos para exportar.")
                return
            
            # Crear datos para CSV (más compatible)
            import csv
            from tkinter import filedialog
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Guardar reporte como..."
            )
            
            if not filename:
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'Tipo', 'Título', 'Característica', 'Color', 'Formato', 'Lote',
                    'Cantidad de cajas', 'Kg por caja', 'Conos por caja',
                    'Cantidad de pallets', 'Kg por pallet', 'Conos por pallet',
                    'Fecha de ingreso'
                ]
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in self.stock:
                    row = {
                        'Tipo': item.get('tipo', ''),
                        'Título': item.get('titulo', ''),
                        'Característica': item.get('caracteristica', ''),
                        'Color': item.get('color', ''),
                        'Formato': item.get('formato', ''),
                        'Lote': item.get('lote', ''),
                        'Cantidad de cajas': item.get('Cantidad de cajas', ''),
                        'Kg por caja': item.get('Cantidad de kilos por caja', ''),
                        'Conos por caja': item.get('Cantidad de conos por caja', ''),
                        'Cantidad de pallets': item.get('Cantidad de pallets', ''),
                        'Kg por pallet': item.get('Cantidad de kilos por pallet', ''),
                        'Conos por pallet': item.get('Cantidad de conos por pallet', ''),
                        'Fecha de ingreso': item.get('fecha_ingreso', '')
                    }
                    writer.writerow(row)
            
            messagebox.showinfo("Éxito", f"Datos exportados exitosamente a:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")
    
    def mostrar_resultado(self, texto):
        """Mostrar resultado en el área de texto"""
        self.text_resultados.delete(1.0, tk.END)
        self.text_resultados.insert(tk.END, texto)
    
    def mostrar_umbrales_actuales(self):
        """Mostrar los umbrales actuales configurados"""
        try:
            reporte = []
            reporte.append("=" * 60)
            reporte.append("CONFIGURACIÓN ACTUAL DE UMBRALES DE STOCK")
            reporte.append("=" * 60)
            reporte.append("")
            
            for tipo, umbrales in self.umbrales_stock_bajo.items():
                reporte.append(f"📦 {tipo.upper()}:")
                reporte.append(f"   • Cajas: {umbrales['cajas']} unidades o menos = STOCK BAJO")
                reporte.append(f"   • Pallets: {umbrales['Palletizado']} unidades o menos = STOCK BAJO")
                reporte.append("")
            
            reporte.append("NOTA:")
            reporte.append("- Los valores son umbrales mínimos por debajo de los cuales")
            reporte.append("  el sistema marcará el stock como 'BAJO' o 'CRÍTICO'")
            reporte.append("- Use 'Configurar Umbrales' para modificar estos valores")
            
            resultado_texto = "\n".join(reporte)
            self.mostrar_resultado(resultado_texto)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al mostrar umbrales: {str(e)}")

    def mostrar_resultado(self, texto):
        """Mostrar resultado en el área de texto"""
        if hasattr(self, 'text_resultados'):
            self.text_resultados.delete(1.0, tk.END)
            self.text_resultados.insert(tk.END, texto)
        else:
            # Si no existe el widget, crear una ventana emergente
            resultado_window = tk.Toplevel(self.root)
            resultado_window.title("Resultados")
            resultado_window.geometry("700x500")
            resultado_window.configure(bg=Colors.BG_PRIMARY)
            
            text_widget = tk.Text(resultado_window, font=("Consolas", 10), 
                                bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY, wrap=tk.WORD)
            text_widget.pack(fill="both", expand=True, padx=20, pady=20)
            text_widget.insert(tk.END, texto)
            text_widget.config(state="disabled")

    def configurar_umbrales_stock(self):
        """Abrir ventana simple para configurar umbrales de stock bajo"""
        # Crear ventana modal
        config_window = tk.Toplevel(self.root)
        config_window.title("Configuración de Umbrales de Stock")
        config_window.geometry("600x700")
        config_window.configure(bg=Colors.BG_PRIMARY)
        config_window.transient(self.root)
        config_window.grab_set()
        config_window.resizable(True, True)
        
        # Centrar ventana
        config_window.update_idletasks()
        x = (config_window.winfo_screenwidth() // 2) - (600 // 2)
        y = (config_window.winfo_screenheight() // 2) - (700 // 2)
        config_window.geometry(f"600x700+{x}+{y}")
        
        # Título
        title_frame = tk.Frame(config_window, bg=Colors.PRIMARY, height=60)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="⚙️ Configurar Umbrales de Stock",
                              font=("Segoe UI", 16, "bold"), bg=Colors.PRIMARY, fg=Colors.TEXT_WHITE)
        title_label.pack(pady=15)
        
        # Contenido principal
        main_frame = tk.Frame(config_window, bg=Colors.BG_PRIMARY)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Instrucciones
        info_label = tk.Label(main_frame, 
                             text="Configure los umbrales mínimos para cada tipo de hilo.\nValores menores o iguales activarán la alerta de STOCK BAJO.",
                             font=("Segoe UI", 11), bg=Colors.BG_PRIMARY, fg=Colors.TEXT_PRIMARY,
                             justify="center")
        info_label.pack(pady=(0, 20))
        
        # Frame para los controles con scroll
        canvas = tk.Canvas(main_frame, bg=Colors.BG_PRIMARY, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=Colors.BG_PRIMARY)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Crear campos de entrada para cada tipo de hilo
        self.umbral_entries = {}
        
        for i, (tipo, umbrales) in enumerate(self.umbrales_stock_bajo.items()):
            # Frame para cada tipo de hilo
            tipo_frame = tk.Frame(scrollable_frame, bg=Colors.BG_CARD, relief="solid", bd=1)
            tipo_frame.pack(fill="x", pady=5, padx=10)
            
            # Título del tipo
            titulo_frame = tk.Frame(tipo_frame, bg=Colors.PRIMARY)
            titulo_frame.pack(fill="x")
            
            tk.Label(titulo_frame, text=f"📦 {tipo}", font=("Segoe UI", 12, "bold"),
                    bg=Colors.PRIMARY, fg=Colors.TEXT_WHITE).pack(pady=8)
            
            # Campos de entrada con estilo moderno
            campos_frame = tk.Frame(tipo_frame, bg=Colors.BG_CARD)
            campos_frame.pack(fill="x", padx=15, pady=15)
            
            # Cajas
            cajas_row = tk.Frame(campos_frame, bg=Colors.BG_CARD)
            cajas_row.pack(fill="x", pady=(0, 10))
            
            tk.Label(cajas_row, text="Umbral Cajas:", font=("Segoe UI", 11, "bold"),
                    bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(side="left")
            
            entry_cajas = tk.Entry(cajas_row, 
                                 font=("Segoe UI", 11), 
                                 width=10, 
                                 justify="center",
                                 bg="#ffffff",
                                 fg=Colors.TEXT_PRIMARY,
                                 relief="solid",
                                 bd=1,
                                 highlightthickness=2,
                                 highlightcolor=Colors.PRIMARY,
                                 highlightbackground=Colors.BG_SECONDARY)
            entry_cajas.pack(side="right")
            entry_cajas.insert(0, str(umbrales["cajas"]))
            
            # Pallets
            pallets_row = tk.Frame(campos_frame, bg=Colors.BG_CARD)
            pallets_row.pack(fill="x")
            
            tk.Label(pallets_row, text="Umbral Pallets:", font=("Segoe UI", 11, "bold"),
                    bg=Colors.BG_CARD, fg=Colors.TEXT_PRIMARY).pack(side="left")
            
            entry_pallets = tk.Entry(pallets_row, 
                                   font=("Segoe UI", 11), 
                                   width=10, 
                                   justify="center",
                                   bg="#ffffff",
                                   fg=Colors.TEXT_PRIMARY,
                                   relief="solid",
                                   bd=1,
                                   highlightthickness=2,
                                   highlightcolor=Colors.PRIMARY,
                                   highlightbackground=Colors.BG_SECONDARY)
            entry_pallets.pack(side="right")
            entry_pallets.insert(0, str(umbrales["Palletizado"]))
            
            self.umbral_entries[tipo] = {
                "cajas": entry_cajas,
                "Palletizado": entry_pallets
            }
        
        # Empaquetar canvas y scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Botones
        buttons_frame = tk.Frame(config_window, bg=Colors.BG_PRIMARY)
        buttons_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        def guardar_umbrales():
            try:
                nuevos_umbrales = {}
                
                for tipo, entries in self.umbral_entries.items():
                    cajas_val = entries["cajas"].get().strip()
                    pallets_val = entries["Palletizado"].get().strip()
                    
                    if not cajas_val or not pallets_val:
                        messagebox.showerror("Error", f"Complete todos los campos para {tipo}")
                        return
                    
                    try:
                        cajas_num = int(cajas_val)
                        pallets_num = int(pallets_val)
                        
                        if cajas_num < 0 or pallets_num < 0:
                            messagebox.showerror("Error", f"Los valores deben ser positivos para {tipo}")
                            return
                        
                        nuevos_umbrales[tipo] = {
                            "cajas": cajas_num,
                            "Palletizado": pallets_num
                        }
                        
                    except ValueError:
                        messagebox.showerror("Error", f"Ingrese valores numéricos válidos para {tipo}")
                        return
                
                # Actualizar umbrales
                self.umbrales_stock_bajo = nuevos_umbrales
                self.guardar_configuracion_umbrales()
                
                # Actualizar tabla si está visible
                if hasattr(self, 'tree_stock'):
                    self.actualizar_tabla_stock()
                
                messagebox.showinfo("Éxito", "¡Umbrales actualizados correctamente!\n\nLos colores en la tabla se han actualizado.")
                config_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar umbrales: {str(e)}")
        
        def restaurar_defaults():
            if messagebox.askyesno("Confirmar", "¿Restaurar valores por defecto?"):
                defaults = {
                    "Algodón": {"cajas": 10, "Palletizado": 3},
                    "Snow": {"cajas": 8, "Palletizado": 2},
                    "Spun": {"cajas": 8, "Palletizado": 2},
                    "Poal": {"cajas": 12, "Palletizado": 4},
                    "Melange": {"cajas": 6, "Palletizado": 2},
                    "Poliester": {"cajas": 5, "Palletizado": 1},
                    "Elastano": {"cajas": 3, "Palletizado": 1}
                }
                
                for tipo, entries in self.umbral_entries.items():
                    if tipo in defaults:
                        entries["cajas"].delete(0, tk.END)
                        entries["cajas"].insert(0, str(defaults[tipo]["cajas"]))
                        entries["Palletizado"].delete(0, tk.END)
                        entries["Palletizado"].insert(0, str(defaults[tipo]["Palletizado"]))
        
        # Botones de acción con estilo moderno y efectos hover
        def on_hover_enter(widget, color):
            def handler(event):
                widget.configure(bg=color)
            return handler
        
        def on_hover_leave(widget, color):
            def handler(event):
                widget.configure(bg=color)
            return handler
        
        btn_restaurar = tk.Button(buttons_frame, 
                                text="⚙️ Restaurar Predeterminados", 
                                font=("Segoe UI", 11, "bold"),
                                bg=Colors.BG_SECONDARY,
                                fg=Colors.TEXT_PRIMARY,
                                bd=0,
                                relief="flat",
                                cursor="hand2",
                                padx=25,
                                pady=12,
                                command=restaurar_defaults)
        btn_restaurar.pack(side="left")
        btn_restaurar.bind("<Enter>", on_hover_enter(btn_restaurar, "#d1d5db"))
        btn_restaurar.bind("<Leave>", on_hover_leave(btn_restaurar, Colors.BG_SECONDARY))
        
        btn_cancelar = tk.Button(buttons_frame, 
                               text="❌ Cancelar", 
                               font=("Segoe UI", 11, "bold"),
                               bg=Colors.ERROR,
                               fg=Colors.TEXT_WHITE,
                               bd=0,
                               relief="flat",
                               cursor="hand2",
                               padx=25,
                               pady=12,
                               command=config_window.destroy)
        btn_cancelar.pack(side="right", padx=(10, 0))
        btn_cancelar.bind("<Enter>", on_hover_enter(btn_cancelar, "#dc2626"))
        btn_cancelar.bind("<Leave>", on_hover_leave(btn_cancelar, Colors.ERROR))
        
        btn_guardar = tk.Button(buttons_frame, 
                              text="💾 Guardar Cambios", 
                              font=("Segoe UI", 11, "bold"),
                              bg=Colors.SUCCESS,
                              fg=Colors.TEXT_WHITE,
                              bd=0,
                              relief="flat",
                              cursor="hand2",
                              padx=25,
                              pady=12,
                              command=guardar_umbrales)
        btn_guardar.pack(side="right")
        btn_guardar.bind("<Enter>", on_hover_enter(btn_guardar, "#16a34a"))
        btn_guardar.bind("<Leave>", on_hover_leave(btn_guardar, Colors.SUCCESS))
        
        # Configurar scroll con rueda del mouse
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        def on_closing():
            canvas.unbind_all("<MouseWheel>")
            config_window.destroy()
        
        config_window.protocol("WM_DELETE_WINDOW", on_closing)

    def guardar_configuracion_umbrales(self):
        """Guardar configuración de umbrales en archivo"""
        try:
            with open("umbrales_config.json", "w", encoding="utf-8") as f:
                json.dump(self.umbrales_stock_bajo, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error al guardar configuración de umbrales: {e}")
    
    def cargar_configuracion_umbrales(self):
        """Cargar configuración de umbrales desde archivo"""
        try:
            if os.path.exists("umbrales_config.json"):
                with open("umbrales_config.json", "r", encoding="utf-8") as f:
                    umbrales_guardados = json.load(f)
                    self.umbrales_stock_bajo.update(umbrales_guardados)
        except Exception as e:
            print(f"Error al cargar configuración de umbrales: {e}")

if __name__ == "__main__":
    app = DepositoApp()
    app.run()
