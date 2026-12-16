"""Etape 2 - Great Expectations : valide les donnees entrantes (Bronze)."""
import sys, duckdb
import great_expectations as gx
import great_expectations.expectations as gxe
from config import DB_PATH

con = duckdb.connect(str(DB_PATH), read_only=True)
df = con.execute("SELECT * FROM bronze_orders").df()
con.close()

context = gx.get_context(mode="ephemeral")
batch = (context.data_sources.add_pandas("bronze")
         .add_dataframe_asset("bronze_orders")
         .add_batch_definition_whole_dataframe("all")
         .get_batch(batch_parameters={"dataframe": df}))

suite = gx.ExpectationSuite(name="bronze_orders_suite")
for e in [
    gxe.ExpectTableColumnsToMatchSet(column_set=[
        "order_id", "customer_id", "customer_email", "city", "product", "category",
        "quantity", "unit_price", "status", "order_date", "loaded_at"]),
    gxe.ExpectTableRowCountToBeBetween(min_value=1),
    gxe.ExpectColumnValuesToNotBeNull(column="order_id"),
    gxe.ExpectColumnValuesToBeUnique(column="order_id"),
    gxe.ExpectColumnValuesToNotBeNull(column="customer_id"),
    gxe.ExpectColumnValuesToMatchRegex(column="customer_email", regex=r"^[^@\s]+@[^@\s]+\.[a-z]+$"),
    gxe.ExpectColumnValuesToMatchRegex(column="quantity", regex=r"^[1-9][0-9]*$"),
    gxe.ExpectColumnValuesToBeInSet(column="status", value_set=["livree", "en_cours", "annulee"]),
]:
    suite.add_expectation(e)

result = batch.validate(suite)
print("[Great Expectations] Resultats :")
for r in result.results:
    cfg = r.expectation_config
    col = cfg.kwargs.get("column", "table")
    print(f"  {'OK  ' if r.success else 'FAIL'} {cfg.type:45s} {col}")

if not result.success:
    print("[Great Expectations] ECHEC - donnees entrantes non conformes")
    sys.exit(1)
print("[Great Expectations] SUCCES")
