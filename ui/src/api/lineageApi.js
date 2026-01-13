import { baseApi } from "./generalApi";

// Построение Lineage
export async function parse(sql, queryId) {
    const response = await baseApi.post(`/parsing/parse`, {"sql_script": sql, "query_id": queryId});
    return response.data;
};

export async function makeLineage(queryId) {
    const response = await baseApi.get(`/query_lineage/lineage/${queryId}`, );
    return response.data;
};