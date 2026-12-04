"""Reads the pack's route and pipeline YAML files."""

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class PipelineFunction:
    pipeline_id: str
    index: int
    function_id: str
    filter: str
    description: str
    final: bool
    conf: dict

    @property
    def label(self) -> str:
        return f"{self.pipeline_id} function {self.index} ({self.function_id})"


class PackConfigGateway:
    def __init__(self, pack_dir: Path):
        self._pipelines_dir = pack_dir / "default" / "pipelines"

    def route_pipeline_ids(self) -> list[str]:
        routes = yaml.safe_load((self._pipelines_dir / "route.yml").read_text())["routes"]
        return [route["pipeline"] for route in routes]

    def pipeline_ids(self) -> set[str]:
        return {path.parent.name for path in self._pipelines_dir.glob("*/conf.yml")}

    def functions(self) -> list[PipelineFunction]:
        functions = []
        for path in sorted(self._pipelines_dir.glob("*/conf.yml")):
            conf = yaml.safe_load(path.read_text())
            for index, function in enumerate(conf.get("functions", [])):
                functions.append(
                    PipelineFunction(
                        pipeline_id=path.parent.name,
                        index=index,
                        function_id=function["id"],
                        filter=str(function.get("filter", "true")),
                        description=function.get("description", ""),
                        final=bool(function.get("final", False)),
                        conf=function.get("conf", {}),
                    )
                )
        return functions
