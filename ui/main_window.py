# import numpy as np
# from PySide6.QtWidgets import (QMainWindow, QSplitter, QTreeWidget,
#     QTreeWidgetItem, QLabel, QSlider, QPushButton, QVBoxLayout,
#     QWidget, QFileDialog)
# from PySide6.QtGui import QImage, QPixmap
# from PySide6.QtCore import Qt
# from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
# from matplotlib.figure import Figure
# from PIL import Image as PILImage

# from utils.image_io import load_image, to_grayscale, save_image as save_image_file
# from core.point_ops import adjust_contrast_brightness, histogram_equalization, otsu_threshold
# from core.filtering import mean_filter, median_filter, gaussian_filter, sobel, prewitt, laplacian, unsharp_mask
# from core.morphology import erode, dilate, opening, closing, zhang_suen


# class HistogramWidget(FigureCanvasQTAgg):
#     def __init__(self):
#         fig = Figure(figsize=(4, 2.5))
#         self.ax = fig.add_subplot(111)
#         super().__init__(fig)

#     def update_histogram(self, img_array):
#         self.ax.clear()
#         self.ax.set_title("Histogramme")
#         self.ax.hist(img_array.flatten(), bins=256, range=(0, 255), color='gray')
#         self.draw()

#     def show_profile(self, profile):
#         self.ax.clear()
#         self.ax.set_title("Profil de ligne")
#         self.ax.set_xlabel("Position (pixels)")
#         self.ax.set_ylabel("Intensité")
#         self.ax.plot(profile, color='blue')
#         self.draw()


# class MainWindow(QMainWindow):
#     def __init__(self):
#         super().__init__()
#         self.setWindowTitle("Custom-IPT")
#         self.setMinimumSize(1200, 700)
#         self.image         = None
#         self.current       = None
#         self.selected_tool = None
#         self.click_points  = []
#         self._build_ui()

#     # ─────────────────────────────────────────
#     # Construction de l'interface
#     # ─────────────────────────────────────────

#     def _build_ui(self):
#         self._build_menu()
#         self._build_sidebar()
#         self._build_image_panel()
#         self._build_params_panel()
#         self.histogram_widget = HistogramWidget()

#         splitter = QSplitter(Qt.Horizontal)
#         splitter.addWidget(self.tree)
#         splitter.addWidget(self.image_label)

#         right = QWidget()
#         right_layout = QVBoxLayout(right)
#         right_layout.addWidget(self.params_widget)
#         right_layout.addWidget(self.histogram_widget)
#         splitter.addWidget(right)

#         splitter.setSizes([200, 700, 300])
#         self.setCentralWidget(splitter)

#     def _build_menu(self):
#         menu = self.menuBar().addMenu("Fichier")
#         menu.addAction("Ouvrir",      self.open_image)
#         menu.addAction("Enregistrer", self.save_image)
#         menu.addAction("Reset",       self.reset_image)

#     def _build_sidebar(self):
#         self.tree = QTreeWidget()
#         self.tree.setHeaderHidden(True)

#         categories = {
#             "Point-to-point": ["Contraste/Luminosité", "Égalisation histogramme", "Seuillage Otsu"],
#             "Filtres":        ["Moyenneur", "Médian", "Gaussien", "Sobel", "Prewitt", "Laplacien", "Netteté"],
#             "Morphologie":    ["Érosion", "Dilatation", "Ouverture", "Fermeture", "Squelette"],
#             "Analyse":        ["Profil de ligne", "Distance pixels"]
#         }

#         for cat, items in categories.items():
#             parent = QTreeWidgetItem([cat])
#             for item in items:
#                 parent.addChild(QTreeWidgetItem([item]))
#             self.tree.addTopLevelItem(parent)
#             parent.setExpanded(True)

#         self.tree.itemClicked.connect(self.on_tool_selected)

#     def _build_params_panel(self):
#         self.params_widget = QWidget()
#         self.params_layout = QVBoxLayout(self.params_widget)

#         # --- Slider taille noyau ---
#         self.slider_label = QLabel("Taille noyau : 3x3  (pour les filtres)")
#         self.slider = QSlider(Qt.Horizontal)
#         self.slider.setMinimum(0)
#         self.slider.setMaximum(2)
#         self.slider.setValue(0)
#         self.slider.setTickPosition(QSlider.TicksBelow)
#         self.slider.setTickInterval(1)
#         self.slider.valueChanged.connect(self.on_slider_changed)  # ← connecté

#         # --- Slider alpha ---
#         self.alpha_label = QLabel("Alpha (contraste) : 1.0")
#         self.alpha_slider = QSlider(Qt.Horizontal)
#         self.alpha_slider.setMinimum(1)
#         self.alpha_slider.setMaximum(30)
#         self.alpha_slider.setValue(10)
#         self.alpha_slider.setTickPosition(QSlider.TicksBelow)
#         self.alpha_slider.setTickInterval(5)
#         self.alpha_slider.valueChanged.connect(self.on_alpha_changed)  # ← connecté

#         # --- Slider beta ---
#         self.beta_label = QLabel("Beta (luminosité) : 0")
#         self.beta_slider = QSlider(Qt.Horizontal)
#         self.beta_slider.setMinimum(-100)
#         self.beta_slider.setMaximum(100)
#         self.beta_slider.setValue(0)
#         self.beta_slider.setTickPosition(QSlider.TicksBelow)
#         self.beta_slider.setTickInterval(25)
#         self.beta_slider.valueChanged.connect(self.on_beta_changed)  # ← connecté

#         # --- Bouton Appliquer ---
#         self.apply_btn = QPushButton("Appliquer")
#         self.apply_btn.clicked.connect(self.apply_tool)

#         # --- Label instructions analyse ---
#         self.info_label = QLabel("")
#         self.info_label.setWordWrap(True)
#         self.info_label.setStyleSheet("color: #0077cc; font-style: italic;")

#         for w in [self.slider_label, self.slider,
#                   self.alpha_label, self.alpha_slider,
#                   self.beta_label, self.beta_slider,
#                   self.apply_btn, self.info_label]:
#             self.params_layout.addWidget(w)

#         self.params_layout.addStretch()

#     def _build_image_panel(self):
#         self.image_label = QLabel("Ouvrez une image...")
#         self.image_label.setAlignment(Qt.AlignCenter)
#         self.image_label.setMinimumSize(600, 500)
#         self.image_label.setStyleSheet("background-color: #1e1e1e; color: white;")
#         self.image_label.mousePressEvent = self.on_image_click

#     # ─────────────────────────────────────────
#     # Callbacks sliders
#     # ─────────────────────────────────────────

#     def on_slider_changed(self, value):
#         sizes = {0: "3x3", 1: "5x5", 2: "7x7"}
#         self.slider_label.setText(f"Taille noyau : {sizes[value]}  (pour les filtres)")

#     def on_alpha_changed(self, value):
#         self.alpha_label.setText(f"Alpha (contraste) : {value / 10.0:.1f}")

#     def on_beta_changed(self, value):
#         self.beta_label.setText(f"Beta (luminosité) : {value}")

#     def on_tool_selected(self, item, column):
#         self.selected_tool = item.text(0)
#         self.click_points  = []

#         if self.selected_tool == "Distance pixels":
#             self.info_label.setText("🖱️ Cliquez sur 2 points dans l'image.")
#         elif self.selected_tool == "Profil de ligne":
#             self.info_label.setText("🖱️ Cliquez sur 2 points pour le profil.")
#         else:
#             self.info_label.setText("")

#     # ─────────────────────────────────────────
#     # Clics sur l'image (Analyse)
#     # ─────────────────────────────────────────

#     def on_image_click(self, event):
#         if self.current is None: return
#         if self.selected_tool not in ["Profil de ligne", "Distance pixels"]: return

#         lw = self.image_label.width()
#         lh = self.image_label.height()
#         ih, iw = self.current.shape[:2]
#         scale = min(lw / iw, lh / ih)
#         ox = (lw - iw * scale) / 2
#         oy = (lh - ih * scale) / 2

#         x = int((event.position().x() - ox) / scale)
#         y = int((event.position().y() - oy) / scale)
#         x = max(0, min(x, iw - 1))
#         y = max(0, min(y, ih - 1))

#         self.click_points.append((x, y))

#         if len(self.click_points) == 1:
#             self.info_label.setText(f"Point 1 : ({x}, {y})\nCliquez sur un 2ème point.")

#         if len(self.click_points) == 2:
#             x1, y1 = self.click_points[0]
#             x2, y2 = self.click_points[1]

#             if self.selected_tool == "Distance pixels":
#                 dist = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
#                 self.setWindowTitle(f"Custom-IPT — Distance : {dist:.1f} pixels")
#                 self.info_label.setText(f"✅ Distance : {dist:.1f} pixels\n({x1},{y1}) → ({x2},{y2})")

#             elif self.selected_tool == "Profil de ligne":
#                 gray = self.current if self.current.ndim == 2 else (
#                     0.299 * self.current[:, :, 0] +
#                     0.587 * self.current[:, :, 1] +
#                     0.114 * self.current[:, :, 2]
#                 )
#                 n  = max(int(np.hypot(x2 - x1, y2 - y1)), 1)
#                 xs = np.linspace(x1, x2, n).astype(int)
#                 ys = np.linspace(y1, y2, n).astype(int)
#                 profile = gray[ys, xs]
#                 self.histogram_widget.show_profile(profile)
#                 self.info_label.setText(f"✅ Profil affiché ({n} pixels)")

#             self.click_points = []

#     # ─────────────────────────────────────────
#     # Affichage
#     # ─────────────────────────────────────────

#     def show_image(self, array):
#         arr = np.clip(array, 0, 255).astype(np.uint8)
#         if arr.ndim == 2:
#             arr = np.stack([arr] * 3, axis=-1)
#         h, w, ch = arr.shape
#         qimg = QImage(arr.data, w, h, ch * w, QImage.Format_RGB888)
#         self.image_label.setPixmap(
#             QPixmap.fromImage(qimg).scaled(
#                 self.image_label.width(), self.image_label.height(), Qt.KeepAspectRatio
#             )
#         )

#     def update_display(self, array):
#         self.show_image(array)
#         gray = array if array.ndim == 2 else (
#             0.299 * array[:, :, 0] +
#             0.587 * array[:, :, 1] +
#             0.114 * array[:, :, 2]
#         )
#         self.histogram_widget.update_histogram(gray)

#     # ─────────────────────────────────────────
#     # Fichier
#     # ─────────────────────────────────────────

#     def open_image(self):
#         path, _ = QFileDialog.getOpenFileName(self, "Ouvrir", "", "Images (*.png *.jpg *.bmp)")
#         if path:
#             pil = PILImage.open(path).convert("RGB")
#             pil.thumbnail((512, 512))
#             self.image   = np.array(pil, dtype=np.float64)
#             self.current = self.image.copy()
#             self.update_display(self.current)
#             self.setWindowTitle("Custom-IPT")

#     def save_image(self):
#         if self.current is None: return
#         path, _ = QFileDialog.getSaveFileName(self, "Enregistrer", "", "PNG (*.png);;JPEG (*.jpg)")
#         if path:
#             save_image_file(self.current, path)

#     def reset_image(self):
#         if self.image is not None:
#             self.current = self.image.copy()
#             self.click_points = []
#             self.update_display(self.current)
#             self.setWindowTitle("Custom-IPT")

#     # ─────────────────────────────────────────
#     # Application des outils
#     # ─────────────────────────────────────────

#     def apply_tool(self):
#         if self.current is None or self.selected_tool is None: return
#         if self.selected_tool in ["Profil de ligne", "Distance pixels"]: return

#         k = [3, 5, 7][self.slider.value()]

#         if self.current.ndim == 3:
#             gray = to_grayscale(self.current)
#         else:
#             gray = self.current

#         result = None

#         if self.selected_tool == "Moyenneur":
#             result = mean_filter(gray, k)
#         elif self.selected_tool == "Médian":
#             result = median_filter(gray, k)
#         elif self.selected_tool == "Gaussien":
#             result = gaussian_filter(gray, k)
#         elif self.selected_tool == "Sobel":
#             result = sobel(gray)
#         elif self.selected_tool == "Prewitt":
#             result = prewitt(gray)
#         elif self.selected_tool == "Laplacien":
#             result = laplacian(gray)
#         elif self.selected_tool == "Netteté":
#             result = unsharp_mask(gray, k)
#         elif self.selected_tool == "Contraste/Luminosité":
#             alpha  = self.alpha_slider.value() / 10.0
#             beta   = self.beta_slider.value()
#             result = adjust_contrast_brightness(gray, alpha, beta)
#         elif self.selected_tool == "Égalisation histogramme":
#             result = histogram_equalization(gray)
#         elif self.selected_tool == "Seuillage Otsu":
#             result, t = otsu_threshold(gray)
#             self.setWindowTitle(f"Custom-IPT — Seuil Otsu : {t}")
#         elif self.selected_tool in ["Érosion", "Dilatation", "Ouverture", "Fermeture", "Squelette"]:
#             if self.image.ndim == 3:
#                 gray_orig = to_grayscale(self.image)
#             else:
#                 gray_orig = self.image
#             _, t    = otsu_threshold(gray_orig)
#             bin_img = (gray_orig >= t).astype(np.uint8)
#             se      = np.ones((3, 3), dtype=np.uint8)
#             if self.selected_tool == "Érosion":      result = erode(bin_img, se)   * 255
#             elif self.selected_tool == "Dilatation": result = dilate(bin_img, se)  * 255
#             elif self.selected_tool == "Ouverture":  result = opening(bin_img, se) * 255
#             elif self.selected_tool == "Fermeture":  result = closing(bin_img, se) * 255
#             elif self.selected_tool == "Squelette":  result = zhang_suen(bin_img)  * 255

#         if result is not None:
#             self.current = result
#             self.update_display(result)

import numpy as np
from PySide6.QtWidgets import (QMainWindow, QSplitter, QTreeWidget,
    QTreeWidgetItem, QLabel, QSlider, QPushButton, QVBoxLayout,
    QHBoxLayout, QWidget, QFileDialog, QGroupBox, QStatusBar, QFrame,
    QSizePolicy, QApplication)
from PySide6.QtGui import QImage, QPixmap, QCursor, QFont
from PySide6.QtCore import Qt, QTimer
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PIL import Image as PILImage

from utils.image_io import load_image, to_grayscale, save_image as save_image_file
from core.point_ops import adjust_contrast_brightness, histogram_equalization, otsu_threshold
from core.filtering import mean_filter, median_filter, gaussian_filter, sobel, prewitt, laplacian, unsharp_mask
from core.morphology import erode, dilate, opening, closing, zhang_suen

# ─────────────────────────────────────────────────────────────
# DARK THEME
# ─────────────────────────────────────────────────────────────
DARK_THEME = """
QMainWindow, QWidget {
    background-color: #1a1a2e;
    color: #e0e0e0;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
}
QMenuBar {
    background-color: #16213e;
    color: #e0e0e0;
    padding: 4px;
    border-bottom: 1px solid #0f3460;
}
QMenuBar::item:selected { background-color: #0f3460; border-radius: 4px; }
QMenu {
    background-color: #16213e;
    color: #e0e0e0;
    border: 1px solid #0f3460;
}
QMenu::item:selected { background-color: #e94560; color: white; }

QTreeWidget {
    background-color: #16213e;
    color: #c0c0d0;
    border: none;
    padding: 6px;
    font-size: 13px;
}
QTreeWidget::item { padding: 5px 4px; border-radius: 4px; }
QTreeWidget::item:hover { background-color: #0f3460; color: #ffffff; }
QTreeWidget::item:selected {
    background-color: #e94560;
    color: #ffffff;
    font-weight: bold;
}

QGroupBox {
    border: 1px solid #0f3460;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
    color: #a0b4d0;
    font-size: 12px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
    color: #e94560;
}

QSlider::groove:horizontal {
    height: 4px;
    background: #0f3460;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #e94560;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
}
QSlider::sub-page:horizontal { background: #e94560; border-radius: 2px; }

QPushButton {
    background-color: #e94560;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 16px;
    font-weight: bold;
    font-size: 13px;
}
QPushButton:hover { background-color: #ff6b81; }
QPushButton:pressed { background-color: #c0334f; }

QPushButton#resetBtn {
    background-color: #0f3460;
    color: #a0b4d0;
}
QPushButton#resetBtn:hover { background-color: #1a4a80; color: white; }

QPushButton#beforeAfterBtn {
    background-color: #1a3a5a;
    color: #5bc4f5;
    border: 1px solid #0f3460;
}
QPushButton#beforeAfterBtn:hover { background-color: #0f3460; color: white; }

/* Boutons toolbar fichier */
QPushButton#toolbarBtn {
    background-color: #16213e;
    color: #c0d0e0;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 7px 14px;
    font-size: 12px;
    font-weight: normal;
}
QPushButton#toolbarBtn:hover { background-color: #0f3460; color: white; }

QLabel#infoLabel {
    color: #5bc4f5;
    font-style: italic;
    font-size: 12px;
    padding: 6px;
    background-color: #0f1e38;
    border-radius: 6px;
    border: 1px solid #0f3460;
}
QLabel#statusCalc {
    color: #f0c040;
    font-weight: bold;
    font-size: 12px;
    padding: 4px 8px;
    background-color: #2a1a00;
    border-radius: 4px;
}
QStatusBar {
    background-color: #16213e;
    color: #6080a0;
    border-top: 1px solid #0f3460;
    font-size: 12px;
    padding: 2px 8px;
}
QSplitter::handle { background-color: #0f3460; width: 2px; }
QFrame#imageFrame {
    background-color: #0d0d1a;
    border: 2px solid #0f3460;
    border-radius: 8px;
}
"""

# ─────────────────────────────────────────────────────────────
# Histogram / Profile widget
# ─────────────────────────────────────────────────────────────
class HistogramWidget(FigureCanvasQTAgg):
    def __init__(self):
        fig = Figure(figsize=(4, 3), facecolor='#16213e')
        self.ax = fig.add_subplot(111)
        super().__init__(fig)
        self._style_ax()
        self.setStyleSheet("background-color: #16213e; border-radius: 6px;")
        self.setMinimumHeight(200)

    def _style_ax(self):
        self.ax.set_facecolor('#0d0d1a')
        self.ax.tick_params(colors='#6080a0', labelsize=8)
        for spine in self.ax.spines.values():
            spine.set_color('#0f3460')
        self.ax.title.set_color('#a0b4d0')
        self.figure.tight_layout(pad=1.5)

    def update_histogram(self, img_array):
        self.ax.clear()
        self._style_ax()
        self.ax.set_title("Histogramme", fontsize=10)
        self.ax.hist(img_array.flatten(), bins=256, range=(0, 255),
                     color='#e94560', alpha=0.85)
        self.draw()

    def show_profile(self, profile):
        self.ax.clear()
        self._style_ax()
        self.ax.set_title("Profil de ligne", fontsize=10)
        self.ax.set_xlabel("Position", fontsize=8, color='#6080a0')
        self.ax.set_ylabel("Intensité", fontsize=8, color='#6080a0')
        self.ax.plot(profile, color='#5bc4f5', linewidth=1.5)
        self.ax.fill_between(range(len(profile)), profile, alpha=0.2, color='#5bc4f5')
        self.draw()


# ─────────────────────────────────────────────────────────────
# Main Window
# ─────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Custom-IPT")
        self.setMinimumSize(1280, 760)
        self.image          = None
        self.current        = None
        self.selected_tool  = None
        self.click_points   = []
        self.showing_before = False   # pour avant/après
        self.setStyleSheet(DARK_THEME)
        self._build_ui()
        self._build_statusbar()

    # ── Construction ──────────────────────────────────────────

    def _build_ui(self):
        # Toolbar fichier en haut
        toolbar = self._build_toolbar()

        self._build_sidebar()
        self._build_image_panel()
        self._build_params_panel()
        self.histogram_widget = HistogramWidget()

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self.sidebar_widget)
        splitter.addWidget(self.image_frame)

        right = QWidget()
        right.setFixedWidth(300)
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(4, 6, 6, 6)
        right_layout.setSpacing(8)
        right_layout.addWidget(self.params_widget)
        right_layout.addWidget(self.histogram_widget)
        splitter.addWidget(right)

        splitter.setSizes([230, 750, 300])

        # Layout principal : toolbar en haut, splitter en dessous
        central = QWidget()
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(toolbar)
        main_layout.addWidget(splitter)
        self.setCentralWidget(central)

    def _build_toolbar(self):
        toolbar = QWidget()
        toolbar.setFixedHeight(48)
        toolbar.setStyleSheet("background-color: #16213e; border-bottom: 1px solid #0f3460;")
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)

        btn_open  = QPushButton("📂  Ouvrir")
        btn_save  = QPushButton("💾  Enregistrer")
        

        for btn in [btn_open, btn_save, ]:
            btn.setObjectName("toolbarBtn")
            btn.setMinimumHeight(32)

        btn_open.clicked.connect(self.open_image)
        btn_save.clicked.connect(self.save_image)

        layout.addWidget(btn_open)
        layout.addWidget(btn_save)
        layout.addSpacing(20)
        layout.addStretch()

        # Label titre à droite
        title = QLabel("Custom-IPT  |  Image Processing Toolbox")
        title.setStyleSheet("color: #2a4a6a; font-size: 12px; font-style: italic;")
        layout.addWidget(title)

        return toolbar

    def _build_sidebar(self):
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setMinimumWidth(220)

        header = QLabel("  🛠  Outils")
        header.setFixedHeight(42)
        header.setStyleSheet("""
            background-color: #0f3460;
            color: #e94560;
            font-weight: bold;
            font-size: 14px;
            padding: 10px 12px;
        """)

        categories = {
            "🎨  Point-to-point": [
                "Contraste/Luminosité",
                "Égalisation histogramme",
                "Seuillage Otsu"
            ],
            "🌀  Filtres": [
                "Moyenneur", "Médian", "Gaussien",
                "Sobel", "Prewitt", "Laplacien", "Netteté"
            ],
            "🔷  Morphologie": [
                "Érosion", "Dilatation", "Ouverture", "Fermeture", "Squelette"
            ],
            "📏  Analyse": [
                "Profil de ligne", "Distance pixels"
            ]
        }

        for cat, items in categories.items():
            parent = QTreeWidgetItem([cat])
            f = parent.font(0); f.setBold(True); parent.setFont(0, f)
            for item in items:
                parent.addChild(QTreeWidgetItem(["   " + item]))
            self.tree.addTopLevelItem(parent)
            parent.setExpanded(True)

        self.tree.itemClicked.connect(self.on_tool_selected)

        self.sidebar_widget = QWidget()
        sl = QVBoxLayout(self.sidebar_widget)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.setSpacing(0)
        sl.addWidget(header)
        sl.addWidget(self.tree)

    def _build_params_panel(self):
        self.params_widget = QWidget()
        layout = QVBoxLayout(self.params_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Groupe Filtre
        grp_filter = QGroupBox("Filtre")
        fl = QVBoxLayout(grp_filter)
        self.slider_label = QLabel("Taille noyau : 3×3")
        self.slider_label.setStyleSheet("color: #a0b4d0; font-size: 12px;")
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(0); self.slider.setMaximum(2); self.slider.setValue(0)
        self.slider.setTickPosition(QSlider.TicksBelow)
        self.slider.setTickInterval(1)
        self.slider.valueChanged.connect(self.on_slider_changed)
        fl.addWidget(self.slider_label)
        fl.addWidget(self.slider)

        # Groupe Contraste
        grp_contrast = QGroupBox("Contraste / Luminosité")
        cl = QVBoxLayout(grp_contrast)
        self.alpha_label = QLabel("Alpha (contraste) : 1.0")
        self.alpha_label.setStyleSheet("color: #a0b4d0; font-size: 12px;")
        self.alpha_slider = QSlider(Qt.Horizontal)
        self.alpha_slider.setMinimum(1); self.alpha_slider.setMaximum(30)
        self.alpha_slider.setValue(10)
        self.alpha_slider.setTickPosition(QSlider.TicksBelow)
        self.alpha_slider.setTickInterval(5)
        self.alpha_slider.valueChanged.connect(self.on_alpha_changed)

        self.beta_label = QLabel("Beta (luminosité) : 0")
        self.beta_label.setStyleSheet("color: #a0b4d0; font-size: 12px;")
        self.beta_slider = QSlider(Qt.Horizontal)
        self.beta_slider.setMinimum(-100); self.beta_slider.setMaximum(100)
        self.beta_slider.setValue(0)
        self.beta_slider.setTickPosition(QSlider.TicksBelow)
        self.beta_slider.setTickInterval(25)
        self.beta_slider.valueChanged.connect(self.on_beta_changed)

        cl.addWidget(self.alpha_label); cl.addWidget(self.alpha_slider)
        cl.addWidget(self.beta_label);  cl.addWidget(self.beta_slider)

        # Bouton Appliquer
        self.apply_btn = QPushButton("▶  Appliquer")
        self.apply_btn.setMinimumHeight(38)
        self.apply_btn.clicked.connect(self.apply_tool)

        #reset
        self.reset_btn = QPushButton("↺  Reset image")
        self.reset_btn.setObjectName("resetBtn")
        self.reset_btn.setMinimumHeight(34)
        self.reset_btn.clicked.connect(self.reset_image)

        # Label info analyse
        self.info_label = QLabel("")
        self.info_label.setObjectName("infoLabel")
        self.info_label.setWordWrap(True)
        self.info_label.setVisible(False)

        layout.addWidget(grp_filter)
        layout.addWidget(grp_contrast)
        layout.addWidget(self.apply_btn)
        layout.addWidget(self.reset_btn)
        layout.addWidget(self.info_label)
        layout.addStretch()

    def _build_image_panel(self):
        self.image_frame = QFrame()
        self.image_frame.setObjectName("imageFrame")
        frame_layout = QVBoxLayout(self.image_frame)
        frame_layout.setContentsMargins(4, 4, 4, 4)

        self.image_label = QLabel("Ouvrez une image  ( 📂 Ouvrir )")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.image_label.setStyleSheet("color: #2a3a5a; font-size: 16px; background: transparent;")
        self.image_label.mousePressEvent = self.on_image_click
        frame_layout.addWidget(self.image_label)

    def _build_statusbar(self):
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Prêt  —  Ouvrez une image pour commencer")

    # ── Callbacks sliders ──────────────────────────────────────

    def on_slider_changed(self, value):
        self.slider_label.setText(f"Taille noyau : {['3×3','5×5','7×7'][value]}")

    def on_alpha_changed(self, value):
        self.alpha_label.setText(f"Alpha (contraste) : {value / 10.0:.1f}")

    def on_beta_changed(self, value):
        self.beta_label.setText(f"Beta (luminosité) : {value}")

    def on_tool_selected(self, item, column):
        tool = item.text(0).strip()
        self.selected_tool = tool
        self.click_points  = []

        if tool in ["Distance pixels", "Profil de ligne"]:
            self.image_label.setCursor(QCursor(Qt.CrossCursor))
            msg = ("🖱️  Cliquez sur 2 points pour mesurer la distance."
                   if tool == "Distance pixels"
                   else "🖱️  Cliquez sur 2 points pour afficher le profil.")
            self.info_label.setText(msg)
            self.info_label.setVisible(True)
        else:
            self.image_label.setCursor(QCursor(Qt.ArrowCursor))
            self.info_label.setVisible(False)

        self.status.showMessage(f"Outil : {tool}")

    # ── Avant / Après ──────────────────────────────────────────

    def toggle_before_after(self):
        if self.image is None or self.current is None: return
        self.showing_before = not self.showing_before
        if self.showing_before:
            self.show_image(self.image)
            self.status.showMessage("Mode AVANT — image originale")
        else:
            self.show_image(self.current)
            self.status.showMessage("Mode APRÈS — image traitée")

    # ── Clics image (Analyse) ──────────────────────────────────

    def on_image_click(self, event):
        if self.current is None: return
        tool = (self.selected_tool or "").strip()
        if tool not in ["Profil de ligne", "Distance pixels"]: return

        lw = self.image_label.width()
        lh = self.image_label.height()
        ih, iw = self.current.shape[:2]
        scale = min(lw / iw, lh / ih)
        ox = (lw - iw * scale) / 2
        oy = (lh - ih * scale) / 2

        x = int((event.position().x() - ox) / scale)
        y = int((event.position().y() - oy) / scale)
        x = max(0, min(x, iw - 1))
        y = max(0, min(y, ih - 1))

        self.click_points.append((x, y))

        if len(self.click_points) == 1:
            self.info_label.setText(f"✅  Point 1 : ({x}, {y})\n🖱️  Cliquez sur un 2ème point.")

        if len(self.click_points) == 2:
            x1, y1 = self.click_points[0]
            x2, y2 = self.click_points[1]

            if tool == "Distance pixels":
                dist = np.sqrt((x2-x1)**2 + (y2-y1)**2)
                self.info_label.setText(f"📏  Distance : {dist:.1f} px\n({x1},{y1}) → ({x2},{y2})")
                self.status.showMessage(f"Distance : {dist:.1f} pixels")

            elif tool == "Profil de ligne":
                gray = self.current if self.current.ndim == 2 else (
                    0.299*self.current[:,:,0] +
                    0.587*self.current[:,:,1] +
                    0.114*self.current[:,:,2]
                )
                n  = max(int(np.hypot(x2-x1, y2-y1)), 1)
                xs = np.linspace(x1, x2, n).astype(int)
                ys = np.linspace(y1, y2, n).astype(int)
                self.histogram_widget.show_profile(gray[ys, xs])
                self.info_label.setText(f"📈  Profil affiché ({n} pixels)")
                self.status.showMessage(f"Profil de ligne : {n} pixels")

            self.click_points = []

    # ── Affichage ──────────────────────────────────────────────

    def show_image(self, array):
        arr = np.clip(array, 0, 255).astype(np.uint8)
        if arr.ndim == 2:
            arr = np.stack([arr]*3, axis=-1)
        h, w, ch = arr.shape
        qimg = QImage(arr.data, w, h, ch*w, QImage.Format_RGB888)
        self.image_label.setPixmap(
            QPixmap.fromImage(qimg).scaled(
                self.image_label.width(), self.image_label.height(),
                Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
        )

    def update_display(self, array):
        self.show_image(array)
        gray = array if array.ndim == 2 else (
            0.299*array[:,:,0] + 0.587*array[:,:,1] + 0.114*array[:,:,2]
        )
        self.histogram_widget.update_histogram(gray)

    # ── Fichier ────────────────────────────────────────────────

    def open_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Ouvrir", "",
                                              "Images (*.png *.jpg *.bmp *.jpeg)")
        if path:
            pil = PILImage.open(path).convert("RGB")
            pil.thumbnail((512, 512))
            self.image   = np.array(pil, dtype=np.float64)
            self.current = self.image.copy()
            self.showing_before = False
            self.update_display(self.current)
            h, w = self.image.shape[:2]
            name = path.replace("\\", "/").split("/")[-1]
            self.setWindowTitle(f"Custom-IPT  —  {name}")
            self.status.showMessage(f"Image chargée : {w}×{h} pixels")

    def save_image(self):
        if self.current is None: return
        path, _ = QFileDialog.getSaveFileName(self, "Enregistrer", "",
                                              "PNG (*.png);;JPEG (*.jpg)")
        if path:
            save_image_file(self.current, path)
            self.status.showMessage(f"Enregistré : {path}")

    def reset_image(self):
        if self.image is not None:
            self.current = self.image.copy()
            self.click_points   = []
            self.showing_before = False
            self.info_label.setVisible(False)
            self.update_display(self.current)
            self.status.showMessage("Image réinitialisée")

    # ── Application des outils ─────────────────────────────────

    def apply_tool(self):
        if self.current is None or self.selected_tool is None: return
        tool = self.selected_tool.strip()
        if tool in ["Profil de ligne", "Distance pixels"]: return

        # Indicateur "Calcul en cours"
        self.status.showMessage(f"⏳  Calcul en cours : {tool} ...")
        QApplication.processEvents()

        k = [3, 5, 7][self.slider.value()]
        gray = to_grayscale(self.current) if self.current.ndim == 3 else self.current

        result = None

        if tool == "Moyenneur":
            result = mean_filter(gray, k)
        elif tool == "Médian":
            result = median_filter(gray, k)
        elif tool == "Gaussien":
            result = gaussian_filter(gray, k)
        elif tool == "Sobel":
            result = sobel(gray)
        elif tool == "Prewitt":
            result = prewitt(gray)
        elif tool == "Laplacien":
            result = laplacian(gray)
        elif tool == "Netteté":
            result = unsharp_mask(gray, k)
        elif tool == "Contraste/Luminosité":
            # Travailler sur l'original pour garder la couleur
            result = adjust_contrast_brightness(
                self.current,   # ← self.current au lieu de gray
                self.alpha_slider.value() / 10.0,
                self.beta_slider.value()
            )
        elif tool == "Égalisation histogramme":
            result = histogram_equalization(gray)
        elif tool == "Seuillage Otsu":
            result, t = otsu_threshold(gray)
            self.status.showMessage(f"✅  Seuillage Otsu — seuil : {t}")
        elif tool in ["Érosion", "Dilatation", "Ouverture", "Fermeture", "Squelette"]:
            gray_orig = to_grayscale(self.image) if self.image.ndim == 3 else self.image
            _, t    = otsu_threshold(gray_orig)
            bin_img = (gray_orig >= t).astype(np.uint8)
            se      = np.ones((3, 3), dtype=np.uint8)
            ops = {"Érosion": erode, "Dilatation": dilate,
                "Ouverture": opening, "Fermeture": closing}

            if tool == "Squelette":
                result = zhang_suen(bin_img) * 255
            elif tool in ops:
                result = ops[tool](bin_img, se) * 255

        if result is not None:
            self.current = result
            self.showing_before = False
            self.update_display(result)
            if tool != "Seuillage Otsu":
                self.status.showMessage(f"✅  {tool} appliqué")