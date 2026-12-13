"""Design pass (2026-12-13): view pages read as a details list, new error and profile cards, quiet empty charts."""

from __future__ import annotations

from tungsten import ChartWidget


def test_view_page_form_is_marked_read_only(admin):
    page = admin.get("/admin/orders/1").text
    assert 'class="grid gap-6 tw-view"' in page
    # the edit page keeps the normal boxes
    assert "tw-view" not in admin.get("/admin/orders/1/edit").text.split("<main", 1)[-1]


def test_error_page_uses_the_kit_card(admin):
    r = admin.get("/admin/no-such-page")
    assert r.status_code == 404
    assert 'data-tw-ui="error-page"' in r.text
    assert "Go back" in r.text and "Back to dashboard" in r.text


def test_profile_page_has_a_summary_card(admin):
    page = admin.get("/admin/profile").text
    assert 'data-tw-ui="profile-summary"' in page
    assert "admin@example.com" in page


def test_chart_with_no_numbers_is_flagged_empty(panel):
    class Nothing(ChartWidget):
        @classmethod
        def data(cls):
            return {"labels": [], "datasets": [{"label": "Sales", "data": []}]}

    class Something(ChartWidget):
        @classmethod
        def data(cls):
            return {"labels": ["a"], "datasets": [{"label": "Sales", "data": [1]}]}

    class Ctx:
        db = user = filters = None

        class request:
            query_params: dict = {}

    assert Nothing.view_data(Ctx)["empty"] is True
    assert Something.view_data(Ctx)["empty"] is False


def test_banner_has_no_decorative_rings(panel):
    src = '{% import "tungsten/components/ui.html" as ui %}{{ ui.banner("Hello") }}'
    html = str(panel.renderer.env.from_string(src).render())
    assert "<circle" not in html


def test_row_actions_are_plain_icons_and_heading_is_hidden(admin):
    page = admin.get("/admin/products").text
    assert "tw-row-actions" in page
    assert '<th class="px-4 py-3" aria-label="Actions"></th>' in page


def test_switch_label_and_tip_sit_beside_the_switch(admin):
    page = admin.get("/admin/system-settings").text
    assert "Receive email notifications</span>" in page  # the tip is inside the label row, not a paragraph below


def test_sidebar_count_leaves_room_for_the_arrow(admin):
    assert "tw-nav-item-parent" in admin.get("/admin/products").text
