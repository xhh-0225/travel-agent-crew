from langchain.tools import tool
from duckduckgo_search import DDGS
import json

class TravelTools:
    @tool("web_search")
    def web_search(query: str) -> str:
        """使用 DuckDuckGo 进行网络搜索，获取最新信息"""
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=10))
                if results:
                    return json.dumps([{"title": r.get("title"), "snippet": r.get("body"), "url": r.get("href")} for r in results], ensure_ascii=False)
                return "未找到相关信息"
        except Exception as e:
            return f"搜索失败: {str(e)}"

    @tool("search_flight_prices")
    def search_flight_prices(origin: str, destination: str, date: str) -> str:
        """搜索指定日期从出发地到目的地的航班价格信息"""
        query = f"flight prices from {origin} to {destination} {date}"
        return TravelTools.web_search(query)

    @tool("search_hotel_prices")
    def search_hotel_prices(destination: str, check_in: str, check_out: str) -> str:
        """搜索指定日期在目的地的酒店价格信息"""
        query = f"hotel prices in {destination} {check_in} to {check_out}"
        return TravelTools.web_search(query)

    @tool("search_tourist_attractions")
    def search_tourist_attractions(destination: str) -> str:
        """搜索目的地的热门旅游景点和开放时间"""
        query = f"top tourist attractions in {destination} opening hours 2024"
        return TravelTools.web_search(query)

    @tool("search_local_food")
    def search_local_food(destination: str) -> str:
        """搜索目的地的当地特色美食和餐厅推荐"""
        query = f"best local food restaurants in {destination} recommended"
        return TravelTools.web_search(query)

    @tool("search_weather")
    def search_weather(destination: str, date: str) -> str:
        """搜索目的地在指定日期的天气情况"""
        query = f"weather forecast for {destination} {date}"
        return TravelTools.web_search(query)

    @tool("search_transportation")
    def search_transportation(destination: str) -> str:
        """搜索目的地的公共交通信息"""
        query = f"public transportation in {destination} metro bus"
        return TravelTools.web_search(query)

    @tool("search_budget_guide")
    def search_budget_guide(destination: str, days: int) -> str:
        """搜索在目的地旅行指定天数的预算指南"""
        query = f"travel budget guide {days} days in {destination}"
        return TravelTools.web_search(query)

    @tool("search_best_time_to_visit")
    def search_best_time_to_visit(destination: str) -> str:
        """搜索前往目的地的最佳旅行时间"""
        query = f"best time to visit {destination} season"
        return TravelTools.web_search(query)