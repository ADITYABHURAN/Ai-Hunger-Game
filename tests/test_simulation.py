"""Tests use a scripted model, so they need neither Ollama nor the network."""
import random

import pytest
from fastapi.testclient import TestClient

import simulation
from agent import Agent, match_agent_name
from api.server import app
from evolution import EvolutionManager
from voting import VotingSystem


class FakeLLM:
    def __init__(self, vote="The Artist"):
        self.vote = vote

    def generate(self, prompt, model=""):
        return f"{self.vote}\nbecause" if "BEST answer" in prompt else "an answer"

    def check_connection(self):
        return True

    def list_models(self):
        return ["fake"]

    def get_stats(self):
        return {}


@pytest.fixture
def sim(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(simulation, "get_llm_interface", FakeLLM)

    def make(**kwargs):
        return simulation.create_simulation(**{"num_agents": 4, "num_rounds": 2, "verbose": False, **kwargs})

    return make


def vote(names, method="single-choice", llm=None):
    agents = [Agent(n, "p") for n in names]
    system = VotingSystem(method)
    result = system.conduct_vote(agents, "q", {n: "a" for n in names}, 1, llm or FakeLLM())
    return system, result


def test_agent_with_no_votes_is_eliminated():
    system, result = vote(["The Artist", "The Skeptic", "The Empath"])
    # The Artist cannot vote for itself, so its vote goes to one of the others.
    zero = [n for n, v in result["votes"].items() if v == 0]
    assert len(zero) == 1
    assert system.get_loser(result) == zero[0]


def test_ties_are_not_always_lost_by_the_first_agent():
    random.seed(1)
    result = {"method": "single-choice", "votes": {"a": 0, "b": 0, "c": 3}}
    assert {VotingSystem().get_loser(result) for _ in range(50)} == {"a", "b"}


@pytest.mark.parametrize("text, expected", [
    ("The Artist", "The Artist"),
    ("Agent The Artist", "The Artist"),
    ("**the artist**", "The Artist"),
    ("The Artist Neo", "The Artist Neo"),
    ("Nobody", None),
])
def test_match_agent_name(text, expected):
    assert match_agent_name(text, ["The Artist", "The Artist Neo"]) == expected


def test_ranked_choice_scores_unranked_agents_zero():
    class Ranker(FakeLLM):
        def generate(self, prompt, model=""):
            return "1. Agent The Artist\nJustification: good"

    system, result = vote(["The Artist", "The Skeptic", "The Empath"], "ranked-choice", Ranker())
    assert set(result["points"]) == {"The Artist", "The Skeptic", "The Empath"}
    assert system.get_winner(result) == "The Artist"


def test_evolved_names_are_unique():
    random.seed(0)
    manager, agents = EvolutionManager(), [Agent("The Artist", "p")]
    for i in range(200):
        agents.append(manager.create_evolved_agent(agents, i))
    assert len({a.name for a in agents}) == len(agents)


def test_full_run_keeps_population_size_and_saves_logs(sim, tmp_path):
    result = sim(num_agents=10, num_rounds=5).run_simulation(["one", "two"])
    assert len(result["final_agents"]) == 10
    assert len({a["name"] for a in result["final_agents"]}) == 10
    assert len(list((tmp_path / "data").glob("*.csv"))) == 2


def test_short_question_list_repeats_in_order(sim):
    s = sim(num_rounds=5)
    s.run_simulation(["one", "two"])
    assert [r["question"] for r in s.get_simulation_data()["rounds"]] == ["one", "two", "one", "two", "one"]


def test_custom_personalities_are_not_doubled(sim):
    s = sim(num_agents=2)
    s.initialize_agents([{"name": "A", "personality": "a"}, {"name": "B", "personality": "b"}])
    s.run_simulation(["q"])
    assert len(s.agents) == 2


def test_log_endpoint_rejects_paths_outside_data():
    client = TestClient(app)
    assert client.get("/simulation/logs/..%5Csecret.json").status_code == 400
    assert client.get("/simulation/logs/missing.json").status_code == 404


def test_justification_stops_before_reviews_of_other_agents():
    llm = FakeLLM()
    llm.generate = lambda prompt, model="": "Agent The Artist\nClear and short.\n\nAgent The Empath\nToo long."
    answers = {"The Artist": "a", "The Empath": "b", "The Skeptic": "c"}
    assert Agent("The Skeptic", "p").vote_on_answers("q", answers, 1, llm) == ("The Artist", "Clear and short.")
