import streamlit as st
import os
import cv2
from streamlit_option_menu import option_menu
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration

# Inicialización estricta de configuración de página
st.set_page_config(
    page_title="GeoDetect - Visión Artificial",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded"
)

from src.config.settings import Settings
from src.ui.styles import UIStyles
from src.camera.video_processor import VideoProcessor
from src.history.history_manager import HistoryManager

# Forzar la inicialización física del entorno de almacenamiento local
Settings.initialize_directories()

# Inyección de estilos CSS globales unificados
UIStyles.inject_dark_theme()

# Inicialización del Gestor de Historial
history_manager = HistoryManager()

# Inicialización obligatoria del Session State de Streamlit (Sección 8)
if "camera_active" not in st.session_state:
    st.session_state.camera_active = False
if "min_area" not in st.session_state:
    st.session_state.min_area = Settings.DEFAULT_MIN_AREA
if "max_shapes" not in st.session_state:
    st.session_state.max_shapes = Settings.DEFAULT_MAX_SHAPES

# Configuración del Sidebar de Navegación Lateral Fijo (Sección 11)
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #3b82f6;'>📐 GeoDetect</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 0.8rem; color: #64748B;'>v1.0.0 | Entorno de Producción</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    selected_menu = option_menu(
        menu_title=None,
        options=["Inicio", "Detector", "Dashboard", "Historial", "Configuración", "Acerca de"],
        icons=["house", "camera-video", "speedometer2", "archive", "gear", "info-circle"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#94A3B8", "font-size": "1rem"}, 
            "nav-link": {"font-size": "0.95rem", "text-align": "left", "margin":"5px", "color":"#E2E8F0"},
            "nav-link-selected": {"background-color": "#3b82f6", "font-weight": "600"}
        }
    )

# --- MÓDULO: INICIO ---
if selected_menu == "Inicio":
    st.markdown("# Bienvenido a GeoDetect")
    st.markdown("### Sistema Inteligente de Reconocimiento Geométrico en Tiempo Real")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("""
        GeoDetect es una plataforma web avanzada de visión artificial diseñada para capturar, procesar, segmentar y categorizar formas geométricas regulares de manera automatizada. 
        
        Mediante el uso de algoritmos sofisticados basados en **OpenCV** y operaciones topológicas sobre contornos, la aplicación es capaz de discriminar dinámicamente:
        * 🔺 **Triángulos** (Estructuras de 3 vértices)
        * 🟩 **Cuadrados** (4 vértices equiláteros)
        * 矩 **Rectángulos** (4 vértices escalenos)
        * ⬠ **Pentágonos** (Estructuras de 5 vértices)
        """)
        if st.button("Iniciar Módulo de Detección 🚀", use_container_width=True):
            st.info("Por favor, diríjase a la pestaña 'Detector' en el menú de la izquierda.")
    with col2:
        st.markdown(UIStyles.render_metric("Estado Operacional", "LISTO"), unsafe_allow_html=True)

# --- MÓDULO: DETECTOR ---
elif selected_menu == "Detector":
    st.markdown("# Panel de Captura y Detección")
    st.markdown("---")
    
    # Sincronizar configuraciones dinámicas del Session State al VideoProcessor antes de renderizar
    VideoProcessor.config["min_area"] = st.session_state.min_area
    VideoProcessor.config["max_shapes"] = st.session_state.max_shapes
    
    col_video, col_actions = st.columns([3, 1])
    
    with col_video:
        st.markdown("### Stream de Video en Vivo")
        
        # Cliente WebRTC optimizado compatible con Streamlit Cloud
        webrtc_ctx = webrtc_streamer(
            key="geodetect-pipeline",
            mode=WebRtcMode.SENDRECV,
            video_processor_factory=VideoProcessor,
            rtc_configuration=RTCConfiguration({"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}),
            media_stream_constraints={"video": True, "audio": False},
            async_processing=True
        )
        
        if webrtc_ctx.state.playing:
            st.session_state.camera_active = True
            st.markdown('<div class="status-indicator status-active">● CÁMERA ACTIVA</div>', unsafe_allow_html=True)
        else:
            st.session_state.camera_active = False
            st.markdown('<div class="status-indicator status-inactive">○ CÁMERA APAGADA</div>', unsafe_allow_html=True)

    with col_actions:
        st.markdown("### Acciones inmediatas")
        
        # Lógica de Captura y Almacenamiento manual en caliente
        if st.button("📸 Capturar Fotograma Actual", use_container_width=True, disabled=not st.session_state.camera_active):
            latest_frame = VideoProcessor.latest_metrics["last_frame_processed"]
            latest_counts = VideoProcessor.latest_metrics["counts"]
            
            if latest_frame is not None and sum(latest_counts.values()) > 0:
                success = history_manager.save_capture(latest_frame, latest_counts)
                if success:
                    st.success("Fotograma indexado correctamente en el historial.")
                else:
                    st.error("Error al guardar la captura física.")
            else:
                st.warning("No se detectaron figuras válidas en el frame para almacenar (RN-05).")

# --- MÓDULO: DASHBOARD ---
elif selected_menu == "Dashboard":
    st.markdown("# Dashboard Analítico de Rendimiento")
    st.markdown("---")
    
    # Lectura de telemetría en tiempo real desde el VideoProcessor
    metrics = VideoProcessor.latest_metrics
    
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.markdown(UIStyles.render_metric("Rendimiento del Sistema", f"{metrics['fps']} FPS"), unsafe_allow_html=True)
    with col_m2:
        status_text = "ACTIVO" if st.session_state.camera_active else "INACTIVO"
        st.markdown(UIStyles.render_metric("Estado de la Cámara (RN-04)", status_text), unsafe_allow_html=True)
    with col_m3:
        st.markdown(UIStyles.render_metric("Total Figuras en Pantalla", metrics['total']), unsafe_allow_html=True)
        
    st.markdown("### Desglose por Tipología Geométrica")
    counts = metrics["counts"]
    
    col_c1, col_c2, col_c3, col_c4 = st.columns(4)
    with col_c1:
        st.markdown(UIStyles.render_metric("🔺 Triángulos", counts.get("Triángulo", 0)), unsafe_allow_html=True)
    with col_c2:
        st.markdown(UIStyles.render_metric("🟩 Cuadrados", counts.get("Cuadrado", 0)), unsafe_allow_html=True)
    with col_c3:
        st.markdown(UIStyles.render_metric("矩 Rectángulos", counts.get("Rectángulo", 0)), unsafe_allow_html=True)
    with col_c4:
        st.markdown(UIStyles.render_metric("⬠ Pentágonos", counts.get("Pentágono", 0)), unsafe_allow_html=True)

# --- MÓDULO: HISTORIAL ---
elif selected_menu == "Historial":
    st.markdown("# Historial de Capturas Analizadas")
    st.markdown("---")
    
    records = history_manager.load_history()
    
    if not records:
        st.info("No se registran capturas guardadas en el repositorio local localmente todavía.")
    else:
        for record in records:
            with st.container():
                col_img, col_info = st.columns([1, 2])
                with col_img:
                    if os.path.exists(record["image_path"]):
                        st.image(record["image_path"], use_container_width=True)
                with col_info:
                    st.markdown(f"#### ID de Registro: `{record['id']}`")
                    st.markdown(f"**Fecha de Adquisición:** {record['date']}")
                    st.markdown(f"**Total Figuras Clasificadas:** {record['total']}")
                    st.json(record["detections"])
                    
                    # Funcionalidad nativa de descarga de archivos binarios
                    if os.path.exists(record["image_path"]):
                        with open(record["image_path"], "rb") as file:
                            st.download_button(
                                label="💾 Descargar Imagen PNG",
                                data=file,
                                file_name=os.path.basename(record["image_path"]),
                                mime="image/png",
                                key=record["id"]
                            )
                st.markdown("---")

# --- MÓDULO: CONFIGURACIÓN ---
elif selected_menu == "Configuración":
    st.markdown("# Parámetros Dinámicos y Filtros Avanzados")
    st.markdown("---")
    
    st.markdown("### Límite de Filtro Topológico (Reglas de Negocio)")
    
    # Persistencia de umbrales mediante Session State de Streamlit
    st.session_state.min_area = st.slider(
        "Área Mínima de Contorno en Píxeles (RN-01)", 
        min_value=500, 
        max_value=10000, 
        value=st.session_state.min_area, 
        step=100
    )
    
    st.session_state.max_shapes = st.slider(
        "Máximo de Figuras Simultáneas en Frame (RN-02)", 
        min_value=1, 
        max_value=10, 
        value=st.session_state.max_shapes, 
        step=1
    )
    
    st.markdown("---")
    st.markdown("### Parámetros Internos del Procesador del Kernel")
    
    # Controles extras mutados directamente al VideoProcessor
    VideoProcessor.config["canny_low"] = st.slider("Canny Threshold Low", 10, 100, VideoProcessor.config["canny_low"])
    VideoProcessor.config["canny_high"] = st.slider("Canny Threshold High", 100, 250, VideoProcessor.config["canny_high"])
    
    st.success("Configuraciones aplicadas y propagadas de forma síncrona.")

# --- MÓDULO: ACERCA DE ---
elif selected_menu == "Acerca de":
    st.markdown("# Especificaciones Técnicas del Proyecto")
    st.markdown("---")
    st.markdown("""
    ### GeoDetect Architecture
    * **Engine de Procesamiento:** OpenCV Pipeline Asíncrono.
    * **Patrón Arquitectónico:** Arquitectura Modular Orientada a Objetos.
    * **Desarrollador:** Sara Camila Ortiz Higuita.
    * **Entorno Académico:** Servicio Nacional de Aprendizaje (SENA) - ADSO.
    
    Desarrollado bajo cumplimiento estricto de requerimientos funcionales y aseguramiento de entrega continua.
    """)