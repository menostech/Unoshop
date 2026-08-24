def test_app_starts_and_creates_all_tables(app, client):
    with app.state.engine.connect() as conn:
        tables = set(
            conn.exec_driver_sql(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).scalars()
        )
    assert {"models", "materials", "products", "product_model_bindings"} <= tables


def test_app_has_admin_and_public_routes(app):
    paths = {route.path for route in app.routes}
    assert "/api/admin/models" in paths
    assert "/api/assets/models/{model_id}" in paths
    assert "/api/products/{product_id}" in paths
