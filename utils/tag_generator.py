from config.constants import COUNTRY_CODES


def generate_iso_tag(country, farm_code, cow_id):
    country_code = COUNTRY_CODES[country]

    return f"{country_code}{farm_code}{cow_id:06d}"