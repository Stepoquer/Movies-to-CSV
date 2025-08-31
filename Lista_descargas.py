import os
import re
import pandas as pd
from tmdbv3api import TMDb, Movie

# --- Configuración ---
# Necesitas una clave API de TMDb. Es gratis y fácil de conseguir en su sitio web.
# Ve a https://www.themoviedb.org/settings/api y crea una cuenta.
tmdb = TMDb()
tmdb.api_key = 'TU_CLAVE_API_AQUI'  # Reemplaza con tu clave API
tmdb.language = 'es' # Opcional: para buscar en español

# Ruta de la carpeta con tus películas
# Cambia esta ruta a donde tengas tus películas descargadas.
movies_path = '/home/usuario/Videos/Peliculas'

# --- Funciones ---
def clean_filename(filename):
    """Limpia el nombre del archivo para obtener el título y el año."""
    # Elimina la extensión del archivo
    name_without_ext = os.path.splitext(filename)[0]
    
    # Extrae el año (ej. 1999) si está entre paréntesis o al final
    year_match = re.search(r'\((\d{4})\)|(\d{4})$', name_without_ext)
    year = year_match.group(1) if year_match else None
    
    # Elimina el año y los metadatos comunes (calidad, grupo de lanzamiento, etc.)
    # Esto es una limpieza básica, puede que necesites ajustarlo.
    clean_name = re.sub(r'\s*[\(\[].*?[\)\]]', '', name_without_ext)
    clean_name = re.sub(r'\.\d{4}\b|\b\d{4}\b', '', clean_name).replace('.', ' ').strip()
    
    return clean_name, year

def get_movie_info(title, year):
    """Busca la película en TMDb y devuelve su título y año correctos."""
    movie = Movie()
    search_results = movie.search(title)
    
    # Filtra los resultados para encontrar la mejor coincidencia
    if search_results:
        # Prioriza la coincidencia por año si es posible
        if year:
            for result in search_results:
                if result.release_date and result.release_date.startswith(str(year)):
                    return result.title, result.release_date[:4]
        
        # Si no hay año o no hay coincidencia, usa el primer resultado
        first_result = search_results[0]
        return first_result.title, first_result.release_date[:4] if first_result.release_date else None
    
    return None, None

# --- Proceso principal ---
def main():
    movies_data = []
    
    print("Escaneando la carpeta de películas...")
    
    for filename in os.listdir(movies_path):
        # Ignora archivos que no sean de video o metadatos
        if filename.endswith(('.mkv', '.mp4', '.avi', '.mov', '.webm')):
            print(f"Procesando: {filename}")
            
            # Limpia el nombre del archivo
            clean_title, file_year = clean_filename(filename)
            
            # Busca la información de la película
            tmdb_title, tmdb_year = get_movie_info(clean_title, file_year)
            
            if tmdb_title:
                movies_data.append({'Title': tmdb_title, 'Year': tmdb_year})
                print(f"  -> Encontrado: {tmdb_title} ({tmdb_year})")
            else:
                print(f"  -> No se encontró una coincidencia para: {clean_title}")
    
    # Crear un DataFrame de pandas y guardarlo en un CSV
    if movies_data:
        df = pd.DataFrame(movies_data)
        df.drop_duplicates(inplace=True) # Elimina duplicados si los hay
        df.to_csv('letterboxd_movies.csv', index=False)
        print("\n¡Proceso completado!")
        print("Se ha generado el archivo 'letterboxd_movies.csv'.")
    else:
        print("\nNo se encontraron películas para procesar.")

if __name__ == "__main__":
    main()

