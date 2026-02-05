⚽ RCL Scouting Intelligence: 3FREF Grupo IX🚀 

Visión General

Este sistema no es solo un dashboard; es un motor de decisión táctica diseñado para el fútbol profesional (específicamente la 3FREF Grupo IX). 

Utiliza técnicas avanzadas de Ciencia de Datos para resolver dos problemas críticos en el fútbol moderno:

Scouting Eficiente: Encontrar jugadores con perfiles específicos bajo restricciones presupuestarias.

Análisis Táctico Preventivo: Identificar patrones de comportamiento del rival antes del pitido inicial.



🧠 El Corazón Tecnológico: Motor de Clones IA

La funcionalidad estrella de esta app es el Algoritmo de Similitud de Coseno.¿Cómo funciona? > No buscamos jugadores por "olfato", sino por vectores matemáticos. El sistema 

toma las métricas de un jugador (Edad, Goles p90, % Titularidad, Disciplina), las normaliza mediante StandardScaler y calcula la cercanía en un espacio n-dimensional usando:

$$\text{sim}(A, B) = \frac{A \cdot B}{\|A\| \|B\|}$$

Esto permite encontrar "matches" técnicos con una precisión estadística superior al ojo humano.



🛠️ Funcionalidades Master

🔍 Scouting Individual: Perfiles detallados con métricas avanzadas (p90) y visualización de rendimiento dinámico.

📊 Informe Pre-Partido: Dashboard estratégico que analiza al rival, detectando automáticamente a sus goleadores, jugadores más agresivos y solidez defensiva comparada con la media de la liga.

🛠️ Ingeniería de Datos: Script robusto de limpieza que maneja valores nulos, conversiones de tipos y normalización de features para asegurar que el modelo de IA no tenga sesgos.

🎨 UI/UX Profesional: Diseño personalizado mediante CSS inyectado en Streamlit, optimizado para ser consultado desde una tablet en el banquillo o en una oficina técnica.

📂 Estructura del Proyectoapp.py: Lógica principal, interfaz y motor de similitud.datos_scouting_final.csv: Dataset enriquecido (2025) con métricas de rendimiento y URLs de escudos/jugadores.StandardScaler: Implementado para evitar que variables con escalas grandes (como Minutos Jugados) opaquen a variables críticas (como Goles p90).




🚀 Instalación y Uso

Clona el repositorio: git clone https://github.com/RCLgroup25/3FREF-GRUPO-IX.git

Instala dependencias: pip install -r requirements.txt

Lanza la plataforma: streamlit run app.py
