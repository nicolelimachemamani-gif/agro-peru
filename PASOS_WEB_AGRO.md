# Pasos para publicar la web (Producción Agrícola del Perú)

1. Descomprimir `app_agro_peru.zip`.
2. Copiar en `app_agro_peru/datos/` los 6 CSV de Drive `Proyecto_Agro_Peru/datos_dashboard`:
   produccion_mensual.csv, produccion_anual.csv, cultivos.csv, estacionalidad.csv, metricas_modelos.csv, pronostico.csv
   (el .pkl no hace falta para la web).
3. Prueba local (opcional): `pip install -r requirements.txt` y `streamlit run app.py`.
4. Crear un repositorio público nuevo en GitHub, por ejemplo `agro-peru`, y subir todo el contenido de la carpeta
   (app.py, requirements.txt, runtime.txt, .streamlit/config.toml, datos/).
5. En https://share.streamlit.io → Create app → elegir el repo, rama main, archivo `app.py`.
   En "Advanced settings" elegir **Python 3.12**. Deploy.
6. Cuando el Power BI esté publicado ("Archivo → Insertar informe → Publicar en la web"), pegar el enlace en
   `POWERBI_URL = ""` dentro de app.py y hacer commit; la app se actualiza sola.
7. APK: mismo procedimiento que antes (WebView o servicio de URL a APK) usando la URL nueva de Streamlit con `?embed=true`.
