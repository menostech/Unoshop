import uuid
from datetime import datetime, timezone

from app.models import Material, Model, Product, ProductModelBinding
from app.schemas.material import MaterialOut
from app.schemas.model import ModelOut

NOW = datetime.now(timezone.utc)


def test_model_out_includes_asset_url():
    record = Model(
        id=uuid.uuid4(),
        name="Chair",
        description="",
        tags=["wood"],
        file_path="models/abc.glb",
        original_filename="chair.glb",
        created_at=NOW,
        updated_at=NOW,
    )
    out = ModelOut.model_validate(record)
    assert out.asset_url == f"/api/assets/models/{record.id}"
    assert out.tags == ["wood"]


def test_material_out_includes_asset_url_and_texture_map():
    record = Material(
        id=uuid.uuid4(),
        name="Oak",
        description="",
        tags=[],
        texture_map={"albedo": "materials/xyz.png"},
        file_path="materials/xyz.png",
        original_filename="oak.png",
        created_at=NOW,
        updated_at=NOW,
    )
    out = MaterialOut.model_validate(record)
    assert out.asset_url == f"/api/assets/materials/{record.id}"
    assert out.texture_map["albedo"] == "materials/xyz.png"


def test_entities_have_expected_columns(app, client):
    with app.state.engine.connect() as conn:
        cols = {
            table: {
                row[1]
                for row in conn.exec_driver_sql(f"PRAGMA table_info({table})").all()
            }
            for table in ("models", "materials", "products", "product_model_bindings")
        }
    assert {"id", "name", "tags", "file_path", "original_filename"} <= cols["models"]
    assert {"id", "name", "texture_map", "file_path"} <= cols["materials"]
    assert {"id", "name"} <= cols["products"]
    assert {"product_id", "model_id", "material_order"} <= cols["product_model_bindings"]


def test_binding_is_unique_per_product(app, client):
    with app.state.sessionmaker() as session:
        p1, p2 = Product(name="A"), Product(name="B")
        session.add_all([p1, p2])
        session.commit()
        session.add_all(
            [
                ProductModelBinding(product_id=p1.id, model_id=uuid.uuid4(), material_order=[]),
                ProductModelBinding(product_id=p2.id, model_id=uuid.uuid4(), material_order=[]),
            ]
        )
        session.commit()
    assert ProductModelBinding.__table__.columns["product_id"].unique