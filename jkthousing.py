import pydeck as pdk
import pandas as pd
import geopandas as gpd

DATA = gpd.read_file("housing_price_and_volume_indonesia/Data/Geospatial_processed/basemap/kecamatan_all.geojson")
DATA = DATA.to_crs(epsg=4326)

LAND_COVER = [[[106.68, -6.37], [106.68, -6.08], [106.98, -6.08], [106.98, -6.37]]]

INITIAL_VIEW_STATE = pdk.ViewState(latitude=-6.2, longitude=106.83, zoom=10.5, max_zoom=16, pitch=45, bearing=0)

housingprices = pd.read_csv("housing_price_and_volume_indonesia/Data/Geospatial_processed/housing_geocoded.csv")


points = gpd.GeoDataFrame(
    housingprices, 
    geometry=gpd.points_from_xy(housingprices['lon'], housingprices['lat']),
    crs="EPSG:4326"
)

joined = gpd.sjoin(points, DATA, how="left", predicate='within')

avg = joined.groupby('Area')['Price_sqm_M'].mean().reset_index()
avg = avg.rename(columns={'Area': 'WADMKC', 'Price_sqm_M': 'Price_sqm_M'})
print(avg.columns)
result = DATA.merge(avg, on='WADMKC', how='left')
result = result.fillna(0)

newdata = result.__geo_interface__


polygon = pdk.Layer(
    DATA,
    LAND_COVER,
    stroked=False,
    get_polygon="-",
    get_fill_color=[0, 0, 0, 20],
)

geojson = pdk.Layer(
    "GeoJsonLayer",
    map,
    opacity=0.5,
    stroked=True,
    filled=True,
    extruded=True,
    wireframe=True,
    get_elevation= "newdata.Price_sqm_M * 20"
)

r = pdk.Deck(layers=[polygon, geojson], initial_view_state=INITIAL_VIEW_STATE)


r.to_html("kecamatan_all.html")
