"""
Tests for PCB Manager - File Loading & Processing
Covers requirements: GBR-001 to GBR-004, EXN-001 to EXN-004, LAY-001 to LAY-003, ERR-001 to ERR-003
"""

from pathlib import Path

import pytest
from shapely.ops import unary_union

from TheAntFarm.shape_core.pcb_manager import PcbObj


def _bounds(gerber) -> tuple:
    return unary_union(list(gerber.geometries)).bounds


class TestPcbObjInitialization:
    """Test PcbObj initialization and default values."""

    def test_initialization(self):
        """Test that PcbObj initializes correctly with default values."""
        pcb = PcbObj()
        assert isinstance(pcb, PcbObj)
        assert pcb.gerbers is not None
        assert pcb.excellons is not None
        assert len(pcb.gerbers) == len(PcbObj.GBR_KEYS)
        assert len(pcb.excellons) == len(PcbObj.EXN_KEYS)

    def test_gerber_keys_initialized(self):
        """Test that all Gerber keys are initialized to None."""
        pcb = PcbObj()
        for key in PcbObj.GBR_KEYS:
            assert key in pcb.gerbers
            assert pcb.gerbers[key] is None

    def test_excellon_keys_initialized(self):
        """Test that all Excellon keys are initialized to None."""
        pcb = PcbObj()
        for key in PcbObj.EXN_KEYS:
            assert key in pcb.excellons
            assert pcb.excellons[key] is None


class TestGerberFileLoading:
    """Tests for Gerber file loading (GBR-001 to GBR-004)."""

    @pytest.fixture
    def pcb(self):
        return PcbObj()

    @pytest.fixture
    def gerber_path(self):
        return Path(__file__).parent.parent / "test_data" / "gerbers"

    def test_load_valid_gerber_inch(self, pcb, gerber_path):
        """GBR-001: Load valid Gerber files in inch format."""
        file_path = gerber_path / "simple_square.gbr"
        result = pcb.load_gerber(str(file_path), "top")
        assert result is True
        assert pcb.gerbers["top"] is not None

    def test_load_valid_gerber_metric(self, pcb, gerber_path):
        """GBR-001: Load valid Gerber files in metric format."""
        file_path = gerber_path / "metric_trace.gbr"
        result = pcb.load_gerber(str(file_path), "top")
        assert result is True
        assert pcb.gerbers["top"] is not None

    def test_load_gerber_circle_aperture(self, pcb, gerber_path):
        """GBR-003: Parse aperture definitions correctly (circle)."""
        file_path = gerber_path / "simple_circle.gbr"
        result = pcb.load_gerber(str(file_path), "top")
        assert result is True
        gerber = pcb.get_gerber("top")
        assert gerber is not None

    def test_load_gerber_multiple_layers(self, pcb, gerber_path):
        """GBR-001: Load multiple Gerber files for different layers."""
        file_path = gerber_path / "simple_square.gbr"

        result_top = pcb.load_gerber(str(file_path), "top")
        result_bottom = pcb.load_gerber(str(file_path), "bottom")

        assert result_top is True
        assert result_bottom is True
        assert pcb.gerbers["top"] is not None
        assert pcb.gerbers["bottom"] is not None

    def test_load_gerber_invalid_tag(self, pcb, gerber_path):
        """ERR-001: Reject invalid layer tags."""
        file_path = gerber_path / "simple_square.gbr"
        result = pcb.load_gerber(str(file_path), "invalid_tag")
        assert result is False

    def test_load_gerber_nonexistent_file(self, pcb):
        """ERR-002: Handle missing files gracefully."""
        result = pcb.load_gerber("/nonexistent/path/file.gbr", "top")
        assert result is False
        assert pcb.gerbers["top"] is None

    def test_load_gerber_invalid_format(self, pcb, gerber_path):
        """ERR-001: Handle invalid/corrupted file formats without crashing."""
        file_path = gerber_path / "invalid.gbr"
        result = pcb.load_gerber(str(file_path), "top")
        assert isinstance(result, bool)
        if result:
            assert pcb.gerbers["top"] is not None

    def test_get_gerber_loaded(self, pcb, gerber_path):
        """GBR-004: Extract layer metadata correctly."""
        file_path = gerber_path / "simple_square.gbr"
        pcb.load_gerber(str(file_path), "top")
        gerber = pcb.get_gerber("top")
        assert gerber is not None

    def test_get_gerber_not_loaded(self, pcb):
        """Test getting a Gerber that hasn't been loaded."""
        gerber = pcb.get_gerber("top")
        assert gerber is None

    def test_get_gerber_invalid_tag(self, pcb):
        """Test getting a Gerber with invalid tag."""
        gerber = pcb.get_gerber("invalid_tag")
        assert gerber is None


class TestExcellonFileLoading:
    """Tests for Excellon/Drill file loading (EXN-001 to EXN-004)."""

    @pytest.fixture
    def pcb(self):
        return PcbObj()

    @pytest.fixture
    def gerber_path(self):
        return Path(__file__).parent.parent / "test_data" / "gerbers"

    def test_load_valid_excellon_metric(self, pcb, gerber_path):
        """EXN-001: Load valid Excellon drill files in metric format."""
        file_path = gerber_path / "simple_drill.drl"
        result = pcb.load_excellon(str(file_path), "drill")
        assert result is True
        assert pcb.excellons["drill"] is not None

    def test_load_valid_excellon_inch(self, pcb, gerber_path):
        """EXN-002: Handle different coordinate formats (imperial)."""
        file_path = gerber_path / "inch_drill.drl"
        result = pcb.load_excellon(str(file_path), "drill")
        assert result is True
        assert pcb.excellons["drill"] is not None

    def test_load_excellon_parses_tools(self, pcb, gerber_path):
        """EXN-003: Parse drill data and produce geometries."""
        file_path = gerber_path / "simple_drill.drl"
        result = pcb.load_excellon(str(file_path), "drill")
        assert result is True
        excellon = pcb.get_excellon("drill")
        assert excellon is not None
        assert hasattr(excellon, "geometries")
        assert len(excellon.geometries) > 0

    def test_load_excellon_invalid_tag(self, pcb, gerber_path):
        """ERR-001: Reject invalid Excellon tags."""
        file_path = gerber_path / "simple_drill.drl"
        result = pcb.load_excellon(str(file_path), "invalid_tag")
        assert result is False

    def test_load_excellon_nonexistent_file(self, pcb):
        """ERR-002: Handle missing Excellon files gracefully."""
        result = pcb.load_excellon("/nonexistent/path/file.drl", "drill")
        assert result is False
        assert pcb.excellons["drill"] is None

    def test_get_excellon_loaded(self, pcb, gerber_path):
        """EXN-003: Retrieve loaded Excellon data."""
        file_path = gerber_path / "simple_drill.drl"
        pcb.load_excellon(str(file_path), "drill")
        excellon = pcb.get_excellon("drill")
        assert excellon is not None

    def test_get_excellon_not_loaded(self, pcb):
        """Test getting Excellon that hasn't been loaded."""
        excellon = pcb.get_excellon("drill")
        assert excellon is None

    def test_get_excellon_invalid_tag(self, pcb):
        """Test getting Excellon with invalid tag."""
        excellon = pcb.get_excellon("invalid_tag")
        assert excellon is None


class TestLayerManagement:
    """Tests for layer management (LAY-001 to LAY-003)."""

    @pytest.fixture
    def pcb(self):
        return PcbObj()

    @pytest.fixture
    def gerber_path(self):
        return Path(__file__).parent.parent / "test_data" / "gerbers"

    def test_layer_types_defined(self):
        """LAY-001: Verify correct layer types are defined."""
        assert "top" in PcbObj.GBR_KEYS
        assert "bottom" in PcbObj.GBR_KEYS
        assert "profile" in PcbObj.GBR_KEYS
        assert "drill" in PcbObj.EXN_KEYS

    def test_get_gerber_layer(self, pcb, gerber_path):
        """LAY-002: Process Gerber layer to geometry."""
        file_path = gerber_path / "simple_square.gbr"
        pcb.load_gerber(str(file_path), "top")
        layer = pcb.get_gerber_layer("top")
        assert layer is not None

    def test_get_gerber_layer_not_loaded(self, pcb):
        """Test getting layer when Gerber not loaded."""
        layer = pcb.get_gerber_layer("top")
        assert layer is None

    def test_get_excellon_layer(self, pcb, gerber_path):
        """LAY-002: Process Excellon layer to geometry."""
        file_path = gerber_path / "simple_drill.drl"
        pcb.load_excellon(str(file_path), "drill")
        layer = pcb.get_excellon_layer("drill")
        assert layer is not None

    def test_get_excellon_layer_not_loaded(self, pcb):
        """Test getting layer when Excellon not loaded."""
        layer = pcb.get_excellon_layer("drill")
        assert layer is None

    def test_init_data_resets_layers(self, pcb, gerber_path):
        """Test that init_data resets all layer data."""
        file_path = gerber_path / "simple_square.gbr"
        pcb.load_gerber(str(file_path), "top")
        assert pcb.gerbers["top"] is not None

        pcb.init_data()
        assert pcb.gerbers["top"] is None


class TestUnitConversion:
    """Tests for unit conversion (LAY-003)."""

    @pytest.fixture
    def pcb(self):
        return PcbObj()

    @pytest.fixture
    def gerber_path(self):
        return Path(__file__).parent.parent / "test_data" / "gerbers"

    def test_inch_to_metric_conversion_gerber(self, pcb, gerber_path):
        """A 1 inch square drawn with a 0.010 inch aperture comes out in millimetres."""
        file_path = gerber_path / "simple_square.gbr"
        result = pcb.load_gerber(str(file_path), "top")
        assert result is True
        gerber = pcb.get_gerber("top")
        assert gerber is not None
        assert _bounds(gerber) == pytest.approx((-0.127, -0.127, 25.527, 25.527))

    def test_inch_and_metric_files_give_the_same_geometry(self, pcb, gerber_path, tmp_path):
        """The square of simple_square.gbr written in millimetres gives the same geometry."""
        metric_square = tmp_path / "metric_square.gbr"
        metric_square.write_text(
            "%FSLAX34Y34*%\n%MOMM*%\n%ADD10C,0.254*%\nD10*\nX0Y0D02*\nX254000Y0D01*\n"
            "X254000Y254000D01*\nX0Y254000D01*\nX0Y0D01*\nM02*\n"
        )
        assert pcb.load_gerber(str(gerber_path / "simple_square.gbr"), "top") is True
        assert pcb.load_gerber(str(metric_square), "bottom") is True

        inch_geometry = unary_union(list(pcb.get_gerber("top").geometries))
        metric_geometry = unary_union(list(pcb.get_gerber("bottom").geometries))
        assert inch_geometry.bounds == pytest.approx(metric_geometry.bounds)
        assert inch_geometry.area == pytest.approx(metric_geometry.area)

    def test_inch_to_metric_conversion_excellon(self, pcb, gerber_path):
        """LAY-003: Handle unit conversions (inch to mm) for Excellon."""
        file_path = gerber_path / "inch_drill.drl"
        result = pcb.load_excellon(str(file_path), "drill")
        assert result is True
        excellon = pcb.get_excellon("drill")
        assert excellon is not None
        assert len(excellon.geometries) > 0

    def test_metric_stays_metric(self, pcb, gerber_path):
        """LAY-003: Metric files stay in metric units."""
        file_path = gerber_path / "metric_trace.gbr"
        result = pcb.load_gerber(str(file_path), "top")
        assert result is True
        gerber = pcb.get_gerber("top")
        assert gerber is not None
        assert _bounds(gerber) == pytest.approx((-0.1, -0.1, 1.1, 1.1))


class TestLayerCache:
    """The conversion of a layer is cached until a new file is loaded."""

    @pytest.fixture
    def pcb(self):
        return PcbObj()

    @pytest.fixture
    def gerber_data_path(self):
        return Path(__file__).parent.parent / "test_data" / "gerbers"

    def test_gerber_layer_is_computed_once(self, pcb, gerber_data_path):
        assert pcb.load_gerber(str(gerber_data_path / "simple_square.gbr"), "top") is True

        first = pcb.get_gerber_layer("top")
        second = pcb.get_gerber_layer("top")

        assert first is second

    def test_loading_a_new_file_invalidates_the_cache(self, pcb, gerber_data_path):
        pcb.load_gerber(str(gerber_data_path / "simple_square.gbr"), "top")
        first = pcb.get_gerber_layer("top")

        pcb.load_gerber(str(gerber_data_path / "simple_square.gbr"), "top")
        second = pcb.get_gerber_layer("top")

        assert first is not second
        assert len(first[0]) == len(second[0])

    def test_excellon_layer_is_computed_once(self, pcb, gerber_data_path):
        assert pcb.load_excellon(str(gerber_data_path / "simple_drill.drl"), "drill") is True

        assert pcb.get_excellon_layer("drill") is pcb.get_excellon_layer("drill")

    def test_loading_does_not_change_the_gerbyx_log_level(self, pcb, gerber_data_path):
        from gerbyx import logger as gerbyx_logger

        level_before = gerbyx_logger.logger.level

        pcb.load_gerber(str(gerber_data_path / "simple_square.gbr"), "top")

        assert gerbyx_logger.logger.level == level_before


class TestLayerGeometryType:
    """The layer is a list of Geom wrappers of the parsed polygons."""

    def test_gerber_layer_contains_geom_objects(self):
        from TheAntFarm.shape_core.geometry_manager import Geom

        pcb = PcbObj()
        gerber = Path(__file__).parent.parent / "test_data" / "gerbers" / "simple_square.gbr"
        pcb.load_gerber(str(gerber), "top")

        geoms, others = pcb.get_gerber_layer("top")

        assert geoms
        assert others == ()
        for geom in geoms:
            assert isinstance(geom, Geom)
            assert geom.geom.geom_type in ("Polygon", "LineString")

    def test_excellon_layer_contains_polygons(self):
        pcb = PcbObj()
        drill = Path(__file__).parent.parent / "test_data" / "gerbers" / "simple_drill.drl"
        pcb.load_excellon(str(drill), "drill")

        geoms, _ = pcb.get_excellon_layer("drill")

        assert geoms
        for geom in geoms:
            assert geom.geom.geom_type == "Polygon"
