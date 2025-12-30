import { baseApi } from "./generalApi";

// Построение Lineage
export async function parse(sql) {
    const response = await baseApi.post(`/parsing/parse`, {"sql_script": sql});
    return response.data;
};

export async function makeLineage(queryId) {
    const response = await baseApi.get(`/query_lineage/lineage/${queryId}`, );
    return response.data;
};