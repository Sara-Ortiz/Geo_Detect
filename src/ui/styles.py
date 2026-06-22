from typing import Any
import streamlit as st

class UIStyles:
    """
    Clase encargada de centralizar e inyectar los estilos CSS unificados 
    y componentes visuales personalizados para la interfaz de GeoDetect.
    """

    @staticmethod
    def inject_dark_theme():
        """ Inyecta los estilos CSS globales en la aplicación Streamlit. """
        st.markdown(
            """
            <style>
            /* Estilos globales y contenedores */
            .status-indicator {
                padding: 6px 12px;
                border-radius: 9999px;
                font-size: 0.875rem;
                font-weight: 600;
                display: inline-flex;
                align-items: center;
                margin-bottom: 15px;
            }
            .status-active {
                background-color: rgba(16, 185, 129, 0.2);
                color: #10B981;
                border: 1px solid rgba(16, 185, 129, 0.4);
            }
            .status-inactive {
                background-color: rgba(239, 68, 68, 0.2);
                color: #EF4444;
                border: 1px solid rgba(239, 68, 68, 0.4);
            }
            
            /* Tarjetas de Métricas */
            .metric-card {
                background-color: #1E293B;
                border: 1px solid #334155;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                margin-bottom: 15px;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            }
            .metric-title {
                font-size: 0.875rem;
                color: #94A3B8;
                font-weight: 500;
                margin-bottom: 8px;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }
            .metric-value {
                font-size: 1.75rem;
                color: #F8FAFC;
                font-weight: 700;
            }
            </style>
            """,
            unsafe_allow_html=True
        )

    @staticmethod
    def render_metric(title: str, value: Any) -> str:
        """ Genera el HTML estructurado para una tarjeta de métrica. """
        return f"""
        <div class="metric-card">
            <div class="metric-title">{title}</div>
            <div class="metric-value">{value}</div>
        </div>
        """