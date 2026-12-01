from quart import jsonify
from quart.views import MethodView
from .web_helper import WebHelper


class TableFetchAPI(MethodView):
    def __init__(self, get_helper_func):
        self.helper_getter = get_helper_func

    async def get(self, table_name: str):
        self.helper: WebHelper = await self.helper_getter()
        result = await self.helper.get_current_table(table_name)
        if result[0] == 404:
            return jsonify({"error": "Table not found"}), 404
        return jsonify(result[1]), result[0]
