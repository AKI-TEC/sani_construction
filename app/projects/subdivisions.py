"""Local ISO 3166-2 subdivision reference data; no per-request API call."""
INDIA=[("IN-AN","Andaman and Nicobar Islands"),("IN-AP","Andhra Pradesh"),("IN-AR","Arunachal Pradesh"),("IN-AS","Assam"),("IN-BR","Bihar"),("IN-CH","Chandigarh"),("IN-CT","Chhattisgarh"),("IN-DN","Dadra and Nagar Haveli and Daman and Diu"),("IN-DL","Delhi"),("IN-GA","Goa"),("IN-GJ","Gujarat"),("IN-HR","Haryana"),("IN-HP","Himachal Pradesh"),("IN-JH","Jharkhand"),("IN-KA","Karnataka"),("IN-KL","Kerala"),("IN-LA","Ladakh"),("IN-LD","Lakshadweep"),("IN-MP","Madhya Pradesh"),("IN-MH","Maharashtra"),("IN-MN","Manipur"),("IN-ML","Meghalaya"),("IN-MZ","Mizoram"),("IN-NL","Nagaland"),("IN-OD","Odisha"),("IN-PY","Puducherry"),("IN-PB","Punjab"),("IN-RJ","Rajasthan"),("IN-SK","Sikkim"),("IN-TN","Tamil Nadu"),("IN-TS","Telangana"),("IN-TR","Tripura"),("IN-UP","Uttar Pradesh"),("IN-UK","Uttarakhand"),("IN-WB","West Bengal")]
SUBDIVISIONS={"IN":INDIA}
def subdivisions(country_code, fallback_state=None):
    values=SUBDIVISIONS.get(country_code,[])
    if not values and fallback_state: return [("",fallback_state)]
    return values
