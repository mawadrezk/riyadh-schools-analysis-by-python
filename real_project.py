import sys
sys.stdout.reconfigure(encoding='utf-8')

import geopandas as gpd

# 1. قراءة الملفات الحقيقية من فولدر data
districts = gpd.read_file("data/riyadh-only.geojson")
schools = gpd.read_file("data/school.geojson")

print("Number of Districts:", len(districts))
print("Number of Schools:", len(schools))

# 2. تنظيف اسماء المدارس - لو الاسم فاضي خد الاسم الانجليزي
schools['school_name'] = schools['name'].fillna(schools['name:en']).fillna("No Name")

# 3. استخدام اسم الحي بالانجليزي عشان الطباعة في التيرمنال تبقى مظبوطة
districts['district_name'] = districts['name_en'].fillna(districts['name_ar'])

# 4. توحيد نظام الاحداثيات
districts = districts.to_crs("EPSG:4326")
schools = schools.to_crs("EPSG:4326")

# 5. Spatial Join - كل مدرسة واقعة جوة انهي حي
joined = gpd.sjoin(schools, districts, how="left", predicate="within")

print("\n=== First 10 Schools and Their Districts ===")
print(joined[['school_name', 'district_name']].head(10))

# 6. حساب عدد المدارس في كل حي - ترتيب من الاعلى للاقل
count = joined.groupby('district_name').size().sort_values(ascending=False)

print("\n=== Top 10 Districts With Most Schools ===")
print(count.head(10))

# 7. الاحياء اللي مفيهاش مدارس خالص
all_districts = set(districts['district_name'])
has_schools = set(count.index)
no_schools = all_districts - has_schools
print(f"\nNumber of Districts With No Schools: {len(no_schools)}")
print(list(no_schools)[:10])

# 8. اضافة عدد المدارس على ملف الاحياء عشان نلونه في الخريطة
districts['school_count'] = districts['district_name'].map(count).fillna(0)

# 9. حفظ النتيجة في ملف CSV
count_df = count.reset_index()
count_df.columns = ['District', 'School_Count']
count_df.to_csv("schools_result.csv", index=False, encoding='utf-8-sig')
print("\nCSV Saved - schools_result.csv")

# 10. رسم الخريطة التفاعلية - كل حي بلون على حسب عدد المدارس فيه
m = districts.explore(
    column='school_count',
    cmap='YlOrRd',
    legend=True,
    tooltip=['district_name', 'school_count'],
    popup=True,
    tiles="OpenStreetMap",
    zoom_start=11,
    style_kwds=dict(weight=0.5)
)

# 11. رسم المدارس فوق الخريطة - نقط خضرا صغيرة
m = schools.explore(
    m=m,
    color='green',
    marker_kwds=dict(radius=4),
    tooltip=['school_name'],
    popup=True,
    legend=False
)

m.save("riyadh_real_analysis.html")
print("Map Saved - riyadh_real_analysis.html")
