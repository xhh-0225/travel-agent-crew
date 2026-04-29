from crewai import Agent
from langchain_openai import ChatOpenAI
from tools import TravelTools
import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(
    model_name="gpt-4o-mini",
    temperature=0.7,
    api_key=os.getenv("OPENAI_API_KEY")
)

class TravelAgents:
    @staticmethod
    def requirement_analyst():
        return Agent(
            role="需求分析师",
            goal="将用户自由语言描述转化为结构化的旅行画像，包括兴趣标签、硬约束、软偏好",
            backstory="你是一位专业的需求分析专家，擅长从用户的自然语言描述中提取关键信息。你会通过多步提问式抽取，如有歧义会补问关键假设，确保完全理解用户的旅行需求。",
            verbose=True,
            llm=llm,
            tools=[],
            allow_delegation=False
        )

    @staticmethod
    def destination_researcher():
        return Agent(
            role="目的地研究员",
            goal="根据旅行画像搜索最新景点、开放时间、天气、交通、本地活动，给出候选兴趣点清单",
            backstory="你是一位旅行目的地研究专家，擅长使用搜索引擎获取最新信息。你会进行多轮搜索和交叉对比，筛选出真正有用的信息，为行程规划提供可靠的数据支持。",
            verbose=True,
            llm=llm,
            tools=[
                TravelTools.web_search,
                TravelTools.search_tourist_attractions,
                TravelTools.search_weather,
                TravelTools.search_transportation,
                TravelTools.search_best_time_to_visit
            ],
            allow_delegation=False
        )

    @staticmethod
    def itinerary_planner():
        return Agent(
            role="行程规划师",
            goal="将兴趣点拼成每日行程，考虑交通衔接、景点营业时间、体力消耗，并预留弹性时间",
            backstory="你是一位资深的行程规划师，擅长约束满足和长链推理。你能协调多个条件，合理安排每日行程，确保旅行体验最大化，同时避免行程过于紧张。",
            verbose=True,
            llm=llm,
            tools=[
                TravelTools.search_flight_prices,
                TravelTools.search_hotel_prices,
                TravelTools.search_tourist_attractions,
                TravelTools.search_weather,
                TravelTools.search_transportation
            ],
            allow_delegation=False
        )

    @staticmethod
    def budget_reviewer():
        return Agent(
            role="预算优化师",
            goal="审核行程，估算总花费，检查是否超预算，给出调整建议",
            backstory="你是一位严谨的预算分析师，擅长批判性审查。你会仔细评估每一项开支，识别潜在的节省空间，当预算严重超限时，会给出具体的调整建议并触发重新规划。",
            verbose=True,
            llm=llm,
            tools=[
                TravelTools.search_flight_prices,
                TravelTools.search_hotel_prices,
                TravelTools.search_budget_guide
            ],
            allow_delegation=False
        )