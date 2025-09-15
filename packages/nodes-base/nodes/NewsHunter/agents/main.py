import dotenv
import argparse
import json

from crewai import Crew, Agent, Task
from crewai.project import CrewBase, agent, task, crew
from langchain_openai import ChatOpenAI

from tools import scrape_tool, search_tool, read_feed_tool

dotenv.load_dotenv()

@CrewBase
class NewsReaderCrew:
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'
    
    @agent
    def classifier_agent(self):
        return Agent(
            config=self.agents_config['classifier_agent'],
            tools=[
                read_feed_tool
            ],
            llm=ChatOpenAI(
                model="openai/local-model",
                base_url="http://localhost:1234/v1",
                api_key="not-needed"
            ),
        )

    @agent
    def summarizer_agent(self):
        return Agent(
            config=self.agents_config['summarizer_agent'],
            tools=[
                scrape_tool
            ],
            llm=ChatOpenAI(
                model="openai/local-model",
                base_url="http://localhost:1234/v1",
                api_key="not-needed"
            ),
        )
    
    @task
    def classification_task(self):
        return Task(
            config=self.tasks_config['classification_task'],
            agent=self.classifier_agent()
        )

    @task
    def summarization_task(self):
        return Task(
            config=self.tasks_config['summarization_task'],
            agent=self.summarizer_agent(),
            context=[self.classification_task()]
        )

    @crew
    def crew(self):
        return Crew(
            agents=[self.classifier_agent(), self.summarizer_agent()],
            tasks=[self.classification_task(), self.summarization_task()],
            verbose=True
        )

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--feed-url', required=True, help='The URL of the RSS feed to process.')
    parser.add_argument('--topic', default='AI agent', help='The topic to classify articles by.')
    args = parser.parse_args()

    inputs = {
        "topic": args.topic,
        "feed_url": args.feed_url
    }

    result = NewsReaderCrew().crew().kickoff(inputs=inputs)
    
    print(json.dumps(result.dict(), indent=2))
