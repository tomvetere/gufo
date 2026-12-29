"""Tests for gufo grid layout."""
import numpy as np
import pandas as pd
import pytest
import matplotlib.pyplot as plt

import gufo
from gufo.core.chart import Chart, chart
from gufo.layout.grid import Grid


# ── Grid construction ───────────────────────────────────────────────

class TestGridConstruction:
    def test_grid_returns_grid(self):
        g = Grid(2, 2)
        assert isinstance(g, Grid)

    def test_grid_is_not_chart(self):
        g = Grid(2, 2)
        assert not isinstance(g, Chart)

    def test_gufo_grid_entry_point(self):
        g = gufo.grid(2, 2)
        assert isinstance(g, Grid)

    def test_custom_figsize(self, sample_df, tmp_path):
        g = Grid(2, 2, figsize=(14, 10))
        g[0, 0] = chart(sample_df).scatter("x", "y")
        g.save(tmp_path / "sized.png")
        assert (tmp_path / "sized.png").exists()

    def test_setitem_rejects_non_chart(self):
        g = Grid(2, 2)
        with pytest.raises(TypeError, match="Chart instance"):
            g[0, 0] = "not a chart"

    @pytest.mark.parametrize("idx", [
        0, "a", "ab", b"\x00\x01", (0,), (0, 1, 2), [0, 1], (0.5, 1), (0, "1"),
        (True, 0), (0, np.bool_(False)), (np.timedelta64(1, "D"), 0),
    ])
    def test_setitem_rejects_malformed_index(self, idx):
        g = Grid(2, 2)
        message = r"Grid panel index.*g\[row, col\]"
        with pytest.raises(TypeError, match=message):
            g[idx] = chart()

    def test_setitem_accepts_numpy_integers(self, sample_df):
        g = Grid(2, 2)
        g[np.int64(1), np.uint8(0)] = chart(sample_df).scatter("x", "y")
        _, axes = g._render()
        assert axes[1, 0].has_data()
        assert axes[1, 0].get_visible()

    def test_setitem_rejects_out_of_range(self):
        g = Grid(2, 2)
        with pytest.raises(IndexError, match="out of range"):
            g[5, 5] = chart()

    def test_getitem_raises_helpful_error(self):
        g = Grid(2, 2)
        with pytest.raises(TypeError, match="write-only"):
            _ = g[0, 0]


# ── Grid panels ────────────────────────────────────────────────────

class TestGridPanels:
    def test_all_mark_types_render(self, sample_df, tmp_path):
        g = Grid(2, 2)
        g[0, 0] = chart(sample_df).scatter("x", "y").title("Scatter")
        g[0, 1] = chart(sample_df).line("x", "y").title("Line")
        g[1, 0] = chart(sample_df).bar("x", "y").title("Bar")
        g[1, 1] = chart(sample_df).histogram("x").title("Histogram")
        g.save(tmp_path / "grid.png")
        assert (tmp_path / "grid.png").exists()

    def test_different_data_per_panel(self, tmp_path):
        df1 = {"x": [1, 2, 3], "y": [4, 5, 6]}
        df2 = {"x": [10, 20], "y": [30, 40]}
        g = Grid(1, 2)
        g[0, 0] = chart(df1).scatter("x", "y")
        g[0, 1] = chart(df2).bar("x", "y")
        g.save(tmp_path / "multi_data.png")
        assert (tmp_path / "multi_data.png").exists()

    def test_grid_suptitle(self, sample_df, tmp_path):
        g = Grid(1, 2).title("Overall Title")
        g[0, 0] = chart(sample_df).scatter("x", "y")
        g[0, 1] = chart(sample_df).line("x", "y")
        path = tmp_path / "suptitle.png"
        g.save(path)
        assert path.exists()

    def test_empty_cells_hidden(self, sample_df, tmp_path):
        g = Grid(2, 2)
        g[0, 0] = chart(sample_df).scatter("x", "y")
        # Leave other 3 cells empty
        g.save(tmp_path / "sparse.png")
        assert (tmp_path / "sparse.png").exists()

    def test_grid_theme(self, sample_df, tmp_path):
        g = Grid(1, 1).theme("gufo_modern")
        g[0, 0] = chart(sample_df).scatter("x", "y")
        g.save(tmp_path / "themed.png")
        assert (tmp_path / "themed.png").exists()

    def test_grid_apply(self, sample_df, tmp_path):
        called = []

        def my_func(fig, axs):
            called.append(True)

        g = Grid(1, 1).apply(my_func)
        g[0, 0] = chart(sample_df).scatter("x", "y")
        g.save(tmp_path / "apply.png")
        assert len(called) == 1


# ── Grid output ─────────────────────────────────────────────────────

class TestGridOutput:
    def test_save(self, sample_df, tmp_path):
        g = gufo.grid(1, 2)
        g[0, 0] = gufo.chart(sample_df).scatter("x", "y")
        g[0, 1] = gufo.chart(sample_df).line("x", "y")
        path = tmp_path / "grid_out.png"
        g.save(str(path))
        assert path.exists()
        assert path.stat().st_size > 0

    def test_save_custom_dpi(self, sample_df, tmp_path):
        g = gufo.grid(1, 1)
        g[0, 0] = gufo.chart(sample_df).scatter("x", "y")
        g.save(tmp_path / "grid_dpi.png", dpi=300)

    @pytest.mark.filterwarnings("ignore:FigureCanvasAgg is non-interactive")
    def test_show_closes_figure(self, sample_df):
        g = gufo.grid(1, 1)
        g[0, 0] = gufo.chart(sample_df).scatter("x", "y")
        before = len(plt.get_fignums())
        g.show()
        assert len(plt.get_fignums()) == before

    @pytest.mark.filterwarnings("ignore:FigureCanvasAgg is non-interactive")
    def test_show_keeps_figure_open_when_interactive(self, sample_df,
                                                     interactive_mode):
        g = gufo.grid(1, 1)
        g[0, 0] = gufo.chart(sample_df).scatter("x", "y")
        before = len(plt.get_fignums())
        g.show()
        assert len(plt.get_fignums()) == before + 1

    @pytest.mark.filterwarnings("ignore:FigureCanvasAgg is non-interactive")
    def test_show_returns_self(self, sample_df):
        g = gufo.grid(1, 1)
        g[0, 0] = gufo.chart(sample_df).scatter("x", "y")
        assert g.show() is g


# ── Grid ratios ────────────────────────────────────────────────────

class TestGridRatios:
    def test_grid_width_height_ratios(self, sample_df, tmp_path):
        g = gufo.grid(2, 2, width_ratios=[3, 1], height_ratios=[1, 3])
        g[0, 0] = gufo.chart(sample_df).scatter("x", "y")
        g[1, 0] = gufo.chart(sample_df).line("x", "y")
        g.save(tmp_path / "ratios.png")
        assert (tmp_path / "ratios.png").exists()

    def test_grid_ratios_none_by_default(self, sample_df, tmp_path):
        g = gufo.grid(1, 2)
        g[0, 0] = gufo.chart(sample_df).scatter("x", "y")
        g[0, 1] = gufo.chart(sample_df).line("x", "y")
        g.save(tmp_path / "no_ratios.png")
        assert (tmp_path / "no_ratios.png").exists()


# ── Jointplot ──────────────────────────────────────────────────────

class TestJointplot:
    @pytest.fixture
    def joint_df(self):
        return pd.DataFrame({
            "x": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            "y": [2, 4, 1, 5, 3, 6, 8, 7, 9, 10],
            "cat": ["a", "b"] * 5,
        })

    def test_jointplot_returns_grid(self, joint_df):
        g = gufo.jointplot(joint_df, "x", "y")
        assert isinstance(g, Grid)

    def test_jointplot_saves(self, joint_df, tmp_path):
        gufo.jointplot(joint_df, "x", "y").save(tmp_path / "j.png")
        assert (tmp_path / "j.png").exists()

    def test_jointplot_with_color(self, joint_df, tmp_path):
        gufo.jointplot(joint_df, "x", "y", color="cat").save(tmp_path / "j.png")

    def test_jointplot_kde_marginals(self, joint_df, tmp_path):
        gufo.jointplot(joint_df, "x", "y", marginal="kde").save(tmp_path / "j.png")

    def test_jointplot_title(self, joint_df):
        g = gufo.jointplot(joint_df, "x", "y").title("My Joint")
        fig, _ = g._render()
        assert fig._suptitle.get_text() == "My Joint"

    def test_jointplot_three_visible_axes(self, joint_df):
        g = gufo.jointplot(joint_df, "x", "y")
        fig, axs = g._render()
        visible = [ax for ax in fig.axes if ax.get_visible()]
        # 3 panels visible (center, top, right), corner hidden
        assert len(visible) == 3


# ── Histogram horizontal ──────────────────────────────────────────

class TestHistogramHorizontal:
    def test_histogram_horizontal(self, sample_df, tmp_path):
        gufo.chart(sample_df).histogram("x", horizontal=True).save(tmp_path / "h.png")

    def test_histogram_horizontal_renders(self, sample_df):
        c = gufo.chart(sample_df).histogram("x", horizontal=True)
        _, axes = c._render()
        # Horizontal histogram has patches
        assert len(axes.patches) > 0
