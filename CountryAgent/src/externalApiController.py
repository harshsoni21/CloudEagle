import requests
from config.testApi import BASE_URL

class ExternalApiController:
    """
    Dedicated client for handling external API calls to REST Countries API.
    """
    # Using BASE_URL from config.testApi
    BASE_URL = BASE_URL

    @classmethod
    def get_country_data(cls, country_name: str):
        url = f"{cls.BASE_URL}/{country_name}"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 404:
                return {"error": f"Could not find information for country: {country_name}"}
            
            response.raise_for_status()
            data = response.json()
            
            if isinstance(data, list) and len(data) > 0:
                return {"api_data": data[0]}
                
            return {"error": f"Unexpected data format received for {country_name}"}
        except requests.exceptions.RequestException as e:
            return {"error": f"API request failed: {str(e)}"}
