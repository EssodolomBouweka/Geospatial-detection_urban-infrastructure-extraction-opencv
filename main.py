import cv2
import numpy as np
import matplotlib.pyplot as plt
import geopandas as gpd
from shapely.geometry import LineString, Polygon
import os

# --- 1. FONCTIONS DE TRAITEMENT ---

def pretraitement(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.medianBlur(gray, 5)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    enhanced = clahe.apply(denoised)
    return enhanced

def detecter_tout(img_rgb, img_enhanced):
    # Routes (Hough)
    edges = cv2.Canny(img_enhanced, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, 50, minLineLength=100, maxLineGap=20)
    
    # Bâtiments (Contours)
    _, thresh = cv2.threshold(img_enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Eau (HSV)
    hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)
    mask_water = cv2.inRange(hsv, np.array([90, 50, 50]), np.array([130, 255, 255]))
    
    # Sport (Ratio & Couleur)
    mask_sport = cv2.inRange(hsv, np.array([35, 50, 50]), np.array([75, 255, 255]))
    cnts_s, _ = cv2.findContours(mask_sport, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    terrains = []
    for c in cnts_s:
        if cv2.contourArea(c) > 1000:
            rect = cv2.minAreaRect(c)
            _, (w, h), _ = rect
            if h > 0 and 1.2 < (max(w, h)/min(w, h)) < 1.8:
                terrains.append(rect)
                
    return lines, contours, mask_water, terrains

# --- 2. EXPORT GIS ---

def exporter_gis(lines, contours, prefix="output/Lome"):
    if not os.path.exists('output'): os.makedirs('output')
    
    # Routes
    if lines is not None:
        geom_r = [LineString([(x1, y1), (x2, y2)]) for [[x1, y1, x2, y2]] in lines]
        gpd.GeoDataFrame(geometry=geom_r).to_file(f"{prefix}_routes.geojson", driver='GeoJSON')
    
    # Bâtiments
    geom_b = [Polygon(c.reshape(-1, 2)) for c in contours if len(c) >= 3 and cv2.contourArea(c) > 200]
    gpd.GeoDataFrame(geometry=geom_b).to_file(f"{prefix}_batiments.shp")

# --- 3. PIPELINE PRINCIPAL ---

def run_pipeline(image_path):
    # Chargement
    img_bgr = cv2.imread(image_path)
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    
    # Traitement
    enhanced = pretraitement(img_bgr)
    lines, contours, water, sports = detecter_tout(img_rgb, enhanced)
    
    # Visualisation Finale
    from matplotlib.lines import Line2D
    overlay = img_rgb.copy()
    
    # Dessins sur l'overlay
    if lines is not None:
        for l in lines:
            x1, y1, x2, y2 = l[0]
            cv2.line(overlay, (x1, y1), (x2, y2), (255, 0, 0), 2)
    for c in contours:
        if cv2.contourArea(c) > 200: cv2.drawContours(overlay, [c], -1, (0, 255, 0), -1)
    overlay[water == 255] = [0, 0, 255]
    for r in sports:
        box = np.int0(cv2.boxPoints(r))
        cv2.drawContours(overlay, [box], 0, (255, 255, 0), -1)

    # Fusion
    final = cv2.addWeighted(overlay, 0.5, img_rgb, 0.5, 0)
    
    # Sauvegarde Image
    plt.imsave("output/carte_synthese.png", final)
    
    # Export GIS
    exporter_gis(lines, contours)
    
    print("✅ Pipeline terminé avec succès. Consultez le dossier 'output/'.")

if __name__ == "__main__":
    # run_pipeline('ton_image.jpg')
    pass