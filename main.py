import os
import json
from dotenv import load_dotenv
from crewai import Crew, Process, Task
from agents import TravelAgents
from tasks import TravelTasks

load_dotenv()

def collect_user_input():
    print("欢迎使用智能旅行规划系统！")
    print("请用自然语言描述你的旅行需求，我会为你规划完美的旅程。")
    print("例如：'我想下个月去云南玩5天，预算5000元，喜欢自然风光和少数民族文化'")
    print("-" * 60)
    user_input = input("请描述你的旅行需求：").strip()
    return user_input

def parse_travel_profile(profile_str):
    try:
        if '{' in profile_str:
            start = profile_str.find('{')
            end = profile_str.rfind('}') + 1
            return json.loads(profile_str[start:end])
    except:
        pass
    return {"destination": "", "days": 3, "budget": "中等", "interests": [], "constraints": {}}

def main():
    if not os.getenv("OPENAI_API_KEY"):
        print("错误：请先配置 OPENAI_API_KEY 环境变量")
        return

    user_input = collect_user_input()
    
    agents = TravelAgents()
    requirement_analyst = agents.requirement_analyst()
    destination_researcher = agents.destination_researcher()
    itinerary_planner = agents.itinerary_planner()
    budget_reviewer = agents.budget_reviewer()

    print("\n[阶段1/4] 需求分析：正在分析你的旅行需求...")
    task1 = Task(
        description=f"""分析用户的旅行需求，将自由语言描述转化为结构化的旅行画像。
        用户输入：{user_input}
        
        需要提取：
        1. 兴趣标签（自然风光、历史文化、美食、海滩、购物、博物馆、户外等）
        2. 硬约束：目的地、出行日期、旅行天数、预算范围、同行人数、必去地点、特殊需求
        3. 软偏好：旅行节奏、住宿偏好、餐饮偏好
        
        如果有信息缺失，请合理假设并在输出中标注。""",
        expected_output="结构化的旅行画像，包含兴趣标签、硬约束、软偏好",
        agent=requirement_analyst
    )
    
    crew1 = Crew(agents=[requirement_analyst], tasks=[task1], verbose=True)
    travel_profile = crew1.kickoff()
    print("\n✅ 需求分析完成")
    print("旅行画像：\n", travel_profile)
    
    profile_data = parse_travel_profile(str(travel_profile))
    destination = profile_data.get("destination", "")
    days = profile_data.get("days", 3)
    budget = profile_data.get("budget", "中等")
    
    if not destination:
        destinations = input("\n请输入你想去的目的地（如：云南丽江、日本东京）：").strip()
        destination = destinations
    
    print(f"\n[阶段2/4] 目的地研究：正在研究 {destination}...")
    task2 = Task(
        description=f"""研究目的地{destination}的最新信息：
        - 热门景点及开放时间
        - 天气情况和最佳旅行季节
        - 当地交通方式
        - 特色活动和美食
        
        旅行画像参考：{travel_profile}""",
        expected_output="详细的目的地研究报告",
        agent=destination_researcher
    )
    
    crew2 = Crew(agents=[destination_researcher], tasks=[task2], verbose=True)
    research_data = crew2.kickoff()
    print("\n✅ 目的地研究完成")
    
    print(f"\n[阶段3/4] 行程规划：正在为 {destination} 规划 {days} 天行程...")
    task3 = Task(
        description=f"""为{destination}规划{days}天详细行程：
        - 考虑景点开放时间和交通衔接
        - 体力消耗适中，预留弹性时间
        - 结合用户兴趣偏好
        
        旅行画像：{travel_profile}
        研究数据：{research_data}""",
        expected_output="详细的每日行程计划",
        agent=itinerary_planner
    )
    
    crew3 = Crew(agents=[itinerary_planner], tasks=[task3], verbose=True)
    itinerary = crew3.kickoff()
    print("\n✅ 行程规划完成")
    
    max_budget_iterations = 3
    budget_ok = False
    current_iteration = 0
    budget_report = ""
    
    while not budget_ok and current_iteration < max_budget_iterations:
        print(f"\n[阶段4/4] 预算审核 (第{current_iteration+1}次)...")
        task4 = Task(
            description=f"""审核行程预算：
            行程安排：{itinerary}
            预算限制：{budget}
            
            需要：估算费用、检查是否超预算、给出调整建议""",
            expected_output="预算审核报告，包含费用明细、总预算、是否超支、调整建议",
            agent=budget_reviewer
        )
        
        crew4 = Crew(agents=[budget_reviewer], tasks=[task4], verbose=True)
        budget_report = crew4.kickoff()
        print("\n✅ 预算审核完成")
        
        if "超出预算" in str(budget_report) or "超支" in str(budget_report):
            current_iteration += 1
            print(f"\n⚠️ 预算超支，正在进行第 {current_iteration+1} 次调整...")
            task3 = Task(
                description=f"""根据预算审核结果重新规划行程：
                原行程：{itinerary}
                预算问题：{budget_report}
                
                需要：替换平价选项、调整行程安排、控制总预算""",
                expected_output="调整后的每日行程计划",
                agent=itinerary_planner
            )
            
            crew3 = Crew(agents=[itinerary_planner], tasks=[task3], verbose=True)
            itinerary = crew3.kickoff()
        else:
            budget_ok = True
    
    print("\n[最终报告] 正在生成旅行手册...")
    task5 = Task(
        description=f"""整合所有信息，生成完整的旅行手册：
        目的地：{destination}
        行程安排：{itinerary}
        预算报告：{budget_report}
        研究数据：{research_data}
        
        输出格式清晰、美观、实用的旅行手册。""",
        expected_output="完整的旅行手册",
        agent=requirement_analyst
    )
    
    crew5 = Crew(agents=[requirement_analyst], tasks=[task5], verbose=True)
    final_report = crew5.kickoff()
    
    print("\n" + "=" * 70)
    print("🎉 你的智能旅行规划已完成！")
    print("=" * 70)
    print(final_report)
    
    save_plan = input("\n是否需要保存旅行手册到文件？(y/n)：").strip().lower()
    if save_plan == 'y':
        filename = f"travel_plan_{destination}.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(str(final_report))
        print(f"旅行手册已保存到 {filename}")

if __name__ == "__main__":
    main()