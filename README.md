# 🎱 Not on my bingo

Bingo temático personalizado para jugar con amigos.

## Setup en 5 pasos

### 1. Crear las tablas en Supabase

1. Ve a [Supabase SQL Editor](https://supabase.com/dashboard/project/xusbwkxlwuvicngwlveo/sql/new)
2. Copia y pega el contenido de `supabase_setup.sql`
3. Pulsa **Run**

### 2. Subir a GitHub

```bash
git init
git add app.py requirements.txt .gitignore README.md supabase_setup.sql
# ⚠️ NO añadas .streamlit/secrets.toml — contiene tus claves
git commit -m "Not on my bingo 🎱"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/not-on-my-bingo.git
git push -u origin main
```

### 3. Crear app en Streamlit Cloud

1. Ve a [share.streamlit.io](https://share.streamlit.io)
2. **New app** → conecta tu repo de GitHub
3. Selecciona `app.py` como main file
4. Antes de hacer Deploy, ve a **Advanced settings → Secrets** y pega:

```toml
SUPABASE_URL = "https://xusbwkxlwuvicngwlveo.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

5. Pulsa **Deploy** 🚀

### 4. Compartir

Tu app estará en `https://TU_USUARIO-not-on-my-bingo-app-XXXX.streamlit.app`

Para compartir un tema específico: añade `?theme=CÓDIGO` al final de la URL.

## Cómo funciona

- **Crear tema**: define el nombre, casillas fijas y cuántas libres tiene cada jugador
- **Unirse**: cada jugador entra con su nombre y rellena sus casillas libres
- **Jugar**: toca cada casilla para tacharla
- **Marcador**: la página del tema muestra el progreso de todos en tiempo real
