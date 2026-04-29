from crewai import Task
from tools import TravelTools

class TravelTasks:
    @staticmethod
    def analyze_requirements(user_input: str):
        return Task(
            description=f"""分析用户的旅行需求，将自由语言描述转化为结构化的旅行画像。
            用户输入：{user_input}
            
            需要提取的信息：
            1. 兴趣标签（如：自然风光、历史文化、美食、海滩、购物、博物馆、户外等）
            2. 硬约束：
               - 目的地（具体城市或国家）
               - 出行日期或时间段
               - 旅行天数
               - 预算范围
               - 同行人数
               - 必去地点（如果有）
               - 特殊需求（如：带小孩、老人、残障设施等）
            3. 软偏好：
               - 旅行节奏（轻松/紧凑）
               - 住宿偏好（酒店/民宿/青旅）
               - 餐饮偏好（当地特色/国际连锁/素食等）
            
            如果有信息缺失或歧义，请提出补充问题。""",
            expected_output="一份结构化的旅行画像 JSON，包含兴趣标签、硬约束、软偏好三个部分",
            agent=None
        )

    @staticmethod
    def research_destination(travel_profile: str):
        return Task(
            description=f"""根据旅行画像进行目的地研究。
            旅行画像：{travel_profile}
            
            需要收集的信息：
            1. 目的地热门景点及开放时间
            2. 推荐旅行季节和天气情况
            3. 当地交通方式和费用
            4. 特色活动和节庆（如有时）
            5. 安全注意事项
            
            进行多轮搜索并交叉对比信息的可靠性。""",
            expected_output="一份详细的目的地研究报告，包含景点清单、开放时间、交通信息、天气情况、活动推荐",
            tools=[
                TravelTools.search_tourist_attractions,
                TravelTools.search_weather,
                TravelTools.search_transportation,
                TravelTools.search_best_time_to_visit,
                TravelTools.web_search
            ],
            agent=None
        )

    @staticmethod
    def plan_itinerary(destination: str, days: int, travel_profile: str, research_data: str):
        return Task(
            description=f"""为目的地{destination}规划{days}天的详细行程。
            旅行画像：{travel_profile}
            研究数据：{research_data}
            
            规划要求：
            1. 每日行程安排合理，考虑景点开放时间
            2. 交通衔接顺畅，避免过长的路程
            3. 体力消耗适中，预留休息和弹性时间
            4. 结合用户兴趣偏好安排活动
            5. 包含餐饮推荐和休息时间
            6. 考虑天气情况安排室内外活动
            
            输出格式：按天列出，每天包含上午、下午、晚上的活动安排。""",
            expected_output="一份详细的每日行程计划，包含日期、活动安排、交通方式、餐饮建议、注意事项",
            tools=[
                TravelTools.search_flight_prices,
                TravelTools.search_hotel_prices,
                TravelTools.search_tourist_attractions,
                TravelTools.search_weather,
                TravelTools.search_transportation
            ],
            agent=None
        )

    @staticmethod
    def review_budget(itinerary: str, budget_limit: str):
        return Task(
            description=f"""审核行程并估算预算。
            行程安排：{itinerary}
            预算限制：{budget_limit}
            
            需要完成：
            1. 逐项估算费用（交通、住宿、餐饮、门票、其他杂费）
            2. 计算总花费
            3. 检查是否超出预算
            4. 如果超预算，给出具体的调整建议（替换平价餐厅、免费活动、调整住宿档次等）
            
            输出格式：预算明细表格 + 省钱建议。""",
            expected_output="一份预算审核报告，包含费用明细、总预算、是否超支、调整建议",
            tools=[
                TravelTools.search_flight_prices,
                TravelTools.search_hotel_prices,
                TravelTools.search_budget_guide
            ],
            agent=None
        )

    @staticmethod
    def generate_final_report(destination: str, itinerary: str, budget_report: str, research_data: str):
        return Task(
            description=f"""整合所有信息，生成完整的旅行手册。
            目的地：{destination}
            行程安排：{itinerary}
            预算报告：{budget_report}
            研究数据：{research_data}
            
            需要输出一份清晰、美观、实用的旅行手册，包含：
            1. 行程概览
            2. 每日详细行程
            3. 美食推荐
            4. 预算明细
            5. 出行小贴士""",
            expected_output="一份完整的旅行手册，格式清晰，内容详实，便于用户打印或保存",
            tools=[],
            agent=None
        )