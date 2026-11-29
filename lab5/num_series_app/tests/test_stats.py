"""Тесты модуля num_series.stats."""

import pytest

from num_series.stats import mean, median, skewness_pearson, spread, summarize


class TestMean:
    @pytest.mark.parametrize(
        "data, expected",
        [
            ([1], 1.0),
            ([1, 2, 3], 2.0),
            ([1, 2, 3, 4], 2.5),
            ([-5, 5], 0.0),
            ([0, 0, 0], 0.0),
        ],
    )
    def test_basic(self, data, expected):
        assert mean(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="пуст"):
            mean([])

    def test_floats(self):
        assert mean([0.1, 0.2, 0.3]) == pytest.approx(0.2)


class TestMedian:
    @pytest.mark.parametrize(
        "data, expected",
        [
            ([1], 1),
            ([1, 2, 3], 2),
            ([3, 1, 2], 2),
            ([1, 2, 3, 4], 2.5),
            ([4, 1, 3, 2], 2.5),
            ([-3, -1, -2], -2),
            ([0, 0, 0, 0], 0),
        ],
    )
    def test_basic(self, data, expected):
        assert median(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            median([])

    def test_resistant_to_outlier(self):
        clean = [1, 2, 3, 4, 5]
        with_outlier = [1, 2, 3, 4, 1000]
        assert median(clean) == 3
        assert median(with_outlier) == 3


class TestSpread:
    @pytest.mark.parametrize(
        "data, expected",
        [
            ([5], 0),
            ([1, 2, 3], 2),
            ([-10, 10], 20),
            ([0, 0, 0], 0),
        ],
    )
    def test_basic(self, data, expected):
        assert spread(data) == expected

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            spread([])


class TestSkewnessPearson:
    @pytest.mark.parametrize(
        "data, expected",
        [
            ([1, 2, 3, 4, 5], 0.0),
            ([10, 10, 10, 10], 0.0),
            ([1, 1, 2, 2, 10], 3.0 * (3.6 - 2.0) / 3.7815340802378076),
        ],
    )
    def test_cases(self, data, expected):
        assert skewness_pearson(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            skewness_pearson([])


class TestSummarize:
    def test_keys(self):
        s = summarize([1, 2, 3, 4, 5])
        assert set(s) == {
            "count",
            "mean",
            "median",
            "spread",
            "skewness_pearson",
            "min",
            "max",
        }

    def test_values(self):
        s = summarize([1, 2, 3, 4, 5])
        assert s["count"] == 5
        assert s["mean"] == pytest.approx(3.0)
        assert s["median"] == 3
        assert s["spread"] == 4
        assert s["skewness_pearson"] == pytest.approx(0.0)
        assert s["min"] == 1
        assert s["max"] == 5

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            summarize([])
