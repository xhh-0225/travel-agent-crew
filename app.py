import streamlit as st
import os
import json
from crewai import Crew, Task
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

st.set_page_config(
    page_title="智能旅行规划系统",
    page_icon="✈️",
    layout="wide"
)

class TravelTools:
    @staticmethod
    def web_search(query: str) -> str:
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=5))
                if results:
                    return json.dumps([{"title": r.get("title"), "snippet": r.get("body"), "url": r.get("href")} for r in results], ensure_ascii=False)
                return "未找到相关信息"
        except Exception as e:
            return f"搜索失败: {str(e)}"

class TravelAgents:
    def __init__(self, llm):
        self.llm = llm
    
    def requirement_analyst(self):
        from crewai import Agent
        return Agent(
            role="需求分析师",
            goal="将用户自由语言描述转化为结构化的旅行画像，包括兴趣标签、硬约束、软偏好",
            backstory="你是一位专业的需求分析专家，擅长从用户的自然语言描述中提取关键信息。",
            verbose=True,
            llm=self.llm,
            tools=[],
            allow_delegation=False
        )
    
    def destination_researcher(self):
        from crewai import Agent
        return Agent(
            role="目的地研究员",
            goal="根据旅行画像搜索最新景点、开放时间、天气、交通、本地活动，给出候选兴趣点清单",
            backstory="你是一位旅行目的地研究专家，擅长使用搜索引擎获取最新信息。",
            verbose=True,
            llm=self.llm,
            tools=[TravelTools.web_search],
            allow_delegation=False
        )
    
    def itinerary_planner(self):
        from crewai import Agent
        return Agent(
            role="行程规划师",
            goal="将兴趣点拼成每日行程，考虑交通衔接、景点营业时间、体力消耗，并预留弹性时间",
            backstory="你是一位资深的行程规划师，擅长约束满足和长链推理。",
            verbose=True,
            llm=self.llm,
            tools=[TravelTools.web_search],
            allow_delegation=False
        )
    
    def budget_reviewer(self):
        from crewai import Agent
        return Agent(
            role="预算优化师",
            goal="审核行程，估算总花费，检查是否超预算，给出调整建议",
            backstory="你是一位严谨的预算分析师，擅长批判性审查。",
            verbose=True,
            llm=self.llm,
            tools=[TravelTools.web_search],
            allow_delegation=False
        )

def main():
    st.title("✈️ 智能旅行规划系统")
    st.markdown("基于 CrewAI 的多 Agent 智能旅行规划助手")
    
    with st.sidebar:
        st.subheader("🔐 API 配置")
        api_key = st.text_input("OpenAI API Key", type="password", 
                              placeholder="sk-...", 
                              help="输入你的 OpenAI API Key")
        
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
            st.success("✅ API Key 已配置")
    
    st.subheader("描述你的旅行需求")
    user_input = st.text_area(
        "请用自然语言描述你的旅行需求",
        placeholder="例如：我想下个月去云南玩5天，预算5000元，喜欢自然风光和少数民族文化，和女朋友一起去",
        height=100
    )
    
    if st.button("🚀 开始规划", disabled=not (api_key and user_input)):
        with st.spinner("正在分析你的需求..."):
            try:
                llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0.7, api_key=api_key)
                agents = TravelAgents(llm)
                
                requirement_analyst = agents.requirement_analyst()
                destination_researcher = agents.destination_researcher()
                itinerary_planner = agents.itinerary_planner()
                budget_reviewer = agents.budget_reviewer()
                
                st.info("📊 阶段1：需求分析")
                task1 = Task(
                    description=f"""分析用户的旅行需求，提取：
                    1. 兴趣标签（自然风光、历史文化、美食等）
                    2. 硬约束：目的地、日期、天数、预算、人数、特殊需求
                    3. 软偏好：旅行节奏、住宿偏好、餐饮偏好
                    用户输入：{user_input}""",
                    expected_output="结构化的旅行画像",
                    agent=requirement_analyst
                )
                crew1 = Crew(agents=[requirement_analyst], tasks=[task1], verbose=True)
                travel_profile = crew1.kickoff()
                st.write("旅行画像：")
                st.write(travel_profile)
                
                profile_data = {}
                try:
                    if '{' in str(travel_profile):
                        start = str(travel_profile).find('{')
                        end = str(travel_profile).rfind('}') + 1
                        profile_data = json.loads(str(travel_profile)[start:end])
                except:
                    pass
                
                destination = profile_data.get("destination", "")
                if not destination:
                    destination = input("请输入目的地：") if not st.session_state.get('destination_input') else st.session_state.destination_input
                
                if not destination:
                    destination = st.text_input("请输入旅行目的地：", key="destination_input")
                    if not destination:
                        st.warning("请输入目的地")
                        return
                
                st.info(f"📍 阶段2：目的地研究 - {destination}")
                task2 = Task(
                    description=f"""研究目的地{destination}的最新信息：
                    - 热门景点及开放时间
                    - 天气情况和最佳旅行季节
                    - 当地交通方式
                    - 特色活动和美食""",
                    expected_output="详细的目的地研究报告",
                    agent=destination_researcher
                )
                crew2 = Crew(agents=[destination_researcher], tasks=[task2], verbose=True)
                research_data = crew2.kickoff()
                
                days = profile_data.get("days", 3)
                st.info(f"🗓️ 阶段3：行程规划 - {days}天")
                task3 = Task(
                    description=f"""为{destination}规划{days}天详细行程：
                    - 考虑景点开放时间和交通衔接
                    - 体力消耗适中，预留弹性时间
                    - 结合用户兴趣偏好""",
                    expected_output="详细的每日行程计划",
                    agent=itinerary_planner
                )
                crew3 = Crew(agents=[itinerary_planner], tasks=[task3], verbose=True)
                itinerary = crew3.kickoff()
                
                budget = profile_data.get("budget", "中等")
                st.info("💰 阶段4：预算审核")
                task4 = Task(
                    description=f"""审核行程预算：
                    预算限制：{budget}
                    需要：估算费用、检查是否超预算、给出调整建议""",
                    expected_output="预算审核报告",
                    agent=budget_reviewer
                )
                crew4 = Crew(agents=[budget_reviewer], tasks=[task4], verbose=True)
                budget_report = crew4.kickoff()
                
                st.info("📝 生成最终旅行手册")
                task5 = Task(
                    description=f"""整合所有信息，生成完整的旅行手册：
                    目的地：{destination}
                    行程安排：{itinerary}
                    预算报告：{budget_report}""",
                    expected_output="完整的旅行手册",
                    agent=requirement_analyst
                )
                crew5 = Crew(agents=[requirement_analyst], tasks=[task5], verbose=True)
                final_report = crew5.kickoff()
                
                st.success("🎉 旅行规划完成！")
                st.markdown("---")
                st.subheader("📖 你的旅行手册")
                st.write(final_report)
                
                st.download_button(
                    label="📥 下载旅行手册",
                    data=str(final_report),
                    file_name=f"travel_plan_{destination}.txt",
                    mime="text/plain"
                )
                
            except Exception as e:
                st.error(f"❌ 发生错误：{str(e)}")
                st.exception(e)

if __name__ == "__main__":
    main()