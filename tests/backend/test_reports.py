"""
Tests for reports API endpoints.
"""
import pytest


VALID_QUARTERS = ["Q1-2025", "Q2-2025", "Q3-2025", "Q4-2025"]


class TestQuarterlyReportsEndpoint:
    """Test suite for the quarterly performance report endpoint."""

    def test_get_quarterly_reports(self, client):
        """Test getting the quarterly report without filters."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        first_quarter = data[0]
        assert "quarter" in first_quarter
        assert "total_orders" in first_quarter
        assert "total_revenue" in first_quarter
        assert "avg_order_value" in first_quarter
        assert "fulfillment_rate" in first_quarter
        assert "delivered_orders" in first_quarter

    def test_quarterly_reports_field_types(self, client):
        """Test that quarterly report fields are proper numeric types."""
        response = client.get("/api/reports/quarterly")
        data = response.json()

        for quarter in data:
            assert quarter["quarter"] in VALID_QUARTERS
            assert isinstance(quarter["total_orders"], int)
            assert isinstance(quarter["delivered_orders"], int)
            assert isinstance(quarter["total_revenue"], (int, float))
            assert isinstance(quarter["avg_order_value"], (int, float))
            assert isinstance(quarter["fulfillment_rate"], (int, float))

            assert quarter["total_orders"] >= 0
            assert quarter["total_revenue"] >= 0
            assert 0 <= quarter["fulfillment_rate"] <= 100

    def test_quarterly_reports_sorted_by_quarter(self, client):
        """Test that quarters are returned in chronological order."""
        response = client.get("/api/reports/quarterly")
        data = response.json()

        quarters = [q["quarter"] for q in data]
        assert quarters == sorted(quarters)

    def test_quarterly_avg_order_value_calculation(self, client):
        """Test that avg_order_value equals revenue divided by order count."""
        response = client.get("/api/reports/quarterly")
        data = response.json()

        for quarter in data:
            if quarter["total_orders"] > 0:
                expected = quarter["total_revenue"] / quarter["total_orders"]
                assert abs(quarter["avg_order_value"] - expected) < 0.01

    def test_quarterly_fulfillment_rate_calculation(self, client):
        """Test that fulfillment_rate is delivered over total, as a percentage."""
        response = client.get("/api/reports/quarterly")
        data = response.json()

        for quarter in data:
            if quarter["total_orders"] > 0:
                expected = (quarter["delivered_orders"] / quarter["total_orders"]) * 100
                assert abs(quarter["fulfillment_rate"] - expected) < 0.1

    def test_get_quarterly_reports_by_warehouse(self, client):
        """Test filtering the quarterly report by warehouse."""
        response = client.get("/api/reports/quarterly?warehouse=Tokyo")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)

        # Totals must match the Tokyo orders only
        orders = client.get("/api/orders?warehouse=Tokyo").json()
        assert sum(q["total_orders"] for q in data) == len(orders)

    def test_get_quarterly_reports_by_status(self, client):
        """Test filtering the quarterly report by order status."""
        response = client.get("/api/reports/quarterly?status=Delivered")
        assert response.status_code == 200

        data = response.json()

        # Every order in the filtered set is delivered, so fulfillment is 100%
        for quarter in data:
            if quarter["total_orders"] > 0:
                assert quarter["fulfillment_rate"] == 100.0
                assert quarter["delivered_orders"] == quarter["total_orders"]

    def test_get_quarterly_reports_by_month(self, client):
        """Test that a single-month filter narrows the report to one quarter."""
        response = client.get("/api/reports/quarterly?month=2025-02")
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 1
        assert data[0]["quarter"] == "Q1-2025"

    def test_get_quarterly_reports_by_quarter(self, client):
        """Test that a quarter filter narrows the report to that quarter."""
        response = client.get("/api/reports/quarterly?month=Q3-2025")
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 1
        assert data[0]["quarter"] == "Q3-2025"

    def test_get_quarterly_reports_multiple_filters(self, client):
        """Test the quarterly report with several filters combined."""
        query = "warehouse=London&category=Sensors&status=Delivered&month=Q1-2025"
        response = client.get(f"/api/reports/quarterly?{query}")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)

        orders = client.get(f"/api/orders?{query}").json()
        assert sum(q["total_orders"] for q in data) == len(orders)

    def test_get_quarterly_reports_filter_all(self, client):
        """Test that the sentinel value 'all' is treated as no filter."""
        unfiltered = client.get("/api/reports/quarterly").json()
        response = client.get(
            "/api/reports/quarterly?warehouse=all&category=all&status=all&month=all"
        )
        assert response.status_code == 200
        assert response.json() == unfiltered

    def test_get_quarterly_reports_no_matches(self, client):
        """Test that a filter matching nothing returns an empty list."""
        response = client.get("/api/reports/quarterly?warehouse=Nonexistent")
        assert response.status_code == 200
        assert response.json() == []


class TestMonthlyTrendsEndpoint:
    """Test suite for the month-over-month trends endpoint."""

    def test_get_monthly_trends(self, client):
        """Test getting monthly trends without filters."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        first_month = data[0]
        assert "month" in first_month
        assert "order_count" in first_month
        assert "revenue" in first_month
        assert "delivered_count" in first_month

    def test_monthly_trends_field_types(self, client):
        """Test that monthly trend fields are proper types."""
        response = client.get("/api/reports/monthly-trends")
        data = response.json()

        for month in data:
            # Month is a YYYY-MM string the frontend parses for labels
            assert isinstance(month["month"], str)
            assert len(month["month"]) == 7
            assert month["month"].startswith("2025-")

            assert isinstance(month["order_count"], int)
            assert isinstance(month["delivered_count"], int)
            assert isinstance(month["revenue"], (int, float))

            assert month["order_count"] >= 0
            assert month["revenue"] >= 0
            assert month["delivered_count"] <= month["order_count"]

    def test_monthly_trends_sorted_by_month(self, client):
        """Test that months are returned in chronological order."""
        response = client.get("/api/reports/monthly-trends")
        data = response.json()

        months = [m["month"] for m in data]
        assert months == sorted(months)

    def test_monthly_trends_revenue_rounded(self, client):
        """Test that revenue is rounded, so the UI needn't trim float noise."""
        response = client.get("/api/reports/monthly-trends")
        data = response.json()

        for month in data:
            assert round(month["revenue"], 2) == month["revenue"]

    def test_get_monthly_trends_by_warehouse(self, client):
        """Test filtering monthly trends by warehouse."""
        response = client.get("/api/reports/monthly-trends?warehouse=San Francisco")
        assert response.status_code == 200

        data = response.json()
        orders = client.get("/api/orders?warehouse=San Francisco").json()
        assert sum(m["order_count"] for m in data) == len(orders)

    def test_get_monthly_trends_by_category(self, client):
        """Test filtering monthly trends by category."""
        response = client.get("/api/reports/monthly-trends?category=Sensors")
        assert response.status_code == 200

        data = response.json()
        orders = client.get("/api/orders?category=Sensors").json()
        assert sum(m["order_count"] for m in data) == len(orders)

    def test_get_monthly_trends_by_month(self, client):
        """Test that a single-month filter returns just that month."""
        response = client.get("/api/reports/monthly-trends?month=2025-05")
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 1
        assert data[0]["month"] == "2025-05"

    def test_get_monthly_trends_by_quarter(self, client):
        """Test that a quarter filter returns that quarter's three months."""
        response = client.get("/api/reports/monthly-trends?month=Q2-2025")
        assert response.status_code == 200

        data = response.json()
        assert [m["month"] for m in data] == ["2025-04", "2025-05", "2025-06"]

    def test_get_monthly_trends_multiple_filters(self, client):
        """Test monthly trends with several filters combined."""
        query = "warehouse=Tokyo&status=Shipped&month=Q4-2025"
        response = client.get(f"/api/reports/monthly-trends?{query}")
        assert response.status_code == 200

        data = response.json()
        orders = client.get(f"/api/orders?{query}").json()
        assert sum(m["order_count"] for m in data) == len(orders)

    def test_get_monthly_trends_no_matches(self, client):
        """Test that a filter matching nothing returns an empty list."""
        response = client.get("/api/reports/monthly-trends?category=Nonexistent")
        assert response.status_code == 200
        assert response.json() == []


class TestReportsCrossValidation:
    """Test that the two report endpoints agree with the raw orders data."""

    def test_quarterly_totals_match_orders(self, client):
        """Test that quarterly order counts sum to the total order count."""
        quarterly = client.get("/api/reports/quarterly").json()
        orders = client.get("/api/orders").json()

        assert sum(q["total_orders"] for q in quarterly) == len(orders)

    def test_monthly_totals_match_orders(self, client):
        """Test that monthly order counts sum to the total order count."""
        monthly = client.get("/api/reports/monthly-trends").json()
        orders = client.get("/api/orders").json()

        assert sum(m["order_count"] for m in monthly) == len(orders)

    def test_quarterly_and_monthly_revenue_agree(self, client):
        """Test that both reports report the same overall revenue."""
        quarterly = client.get("/api/reports/quarterly").json()
        monthly = client.get("/api/reports/monthly-trends").json()

        quarterly_revenue = sum(q["total_revenue"] for q in quarterly)
        monthly_revenue = sum(m["revenue"] for m in monthly)

        assert abs(quarterly_revenue - monthly_revenue) < 0.01

    def test_quarterly_revenue_matches_orders(self, client):
        """Test that quarterly revenue matches the sum of order values."""
        quarterly = client.get("/api/reports/quarterly").json()
        orders = client.get("/api/orders").json()

        expected = sum(order["total_value"] for order in orders)
        actual = sum(q["total_revenue"] for q in quarterly)

        assert abs(actual - expected) < 0.01

    def test_filters_agree_across_report_endpoints(self, client):
        """Test that both report endpoints honor a filter identically."""
        query = "warehouse=London&category=Actuators"

        quarterly = client.get(f"/api/reports/quarterly?{query}").json()
        monthly = client.get(f"/api/reports/monthly-trends?{query}").json()

        assert sum(q["total_orders"] for q in quarterly) == sum(
            m["order_count"] for m in monthly
        )
        assert abs(
            sum(q["total_revenue"] for q in quarterly)
            - sum(m["revenue"] for m in monthly)
        ) < 0.01
