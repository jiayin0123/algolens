"""单进程托管前端的契约。

这些测试保证：API 不会被前端回落吞掉，页面能正常返回，路径穿越走不通。
"""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import DIST, app

has_dist = pytest.mark.skipif(
    not (DIST / "index.html").exists(),
    reason="前端还没构建（cd frontend && pnpm build）",
)

client = TestClient(app)


@has_dist
def test_root_serves_index_html():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert '<div id="root">' in response.text


@has_dist
def test_spa_route_falls_back_to_index():
    """/algorithms/quick-sort 这类前端路由要能直接刷新。"""
    response = client.get("/algorithms/quick-sort")
    assert response.status_code == 200
    assert '<div id="root">' in response.text


@has_dist
def test_assets_are_served():
    assets = sorted((DIST / "assets").glob("*.js"))
    assert assets, "dist/assets 里没有 JS"
    response = client.get(f"/assets/{assets[0].name}")
    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]


def test_api_is_not_shadowed():
    """API 路由必须优先于前端回落。"""
    assert client.get("/api/v1/health").status_code == 200


def test_unknown_api_path_returns_json_404():
    response = client.get("/api/v1/does-not-exist")
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"


@has_dist
def test_path_traversal_is_blocked():
    response = client.get("/../backend/app/main.py")
    # 允许归一化到 index.html，但绝不能返回源码
    assert "from __future__" not in response.text


@has_dist
def test_gzip_is_enabled():
    body = {"params": {"items": list(range(1, 60))}}
    response = client.post(
        "/api/v1/algorithms/bubble-sort/run",
        json=body,
        headers={"Accept-Encoding": "gzip"},
    )
    assert response.status_code == 200
    assert response.headers.get("content-encoding") == "gzip"