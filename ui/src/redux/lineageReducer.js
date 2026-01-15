import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import * as lineageApi from "../api/lineageApi";

// Построение Lineage
export const makeLineage = createAsyncThunk(
  "params/makeLineage",
  async ({ sql, queryId }) => {
    // await lineageApi.parse(sql, queryId);
    // const lineageResponse = await lineageApi.makeLineage(queryId);
    const lineageResponse = await lineageApi.makeLineage("43a0ffdd-cf79-463f-a21e-e520c0d7e2c6");
    return { queryId, lineage: lineageResponse.data };
  }
);


function makeEmptyQuery(queryId = null) {
  if (queryId === null) {
    queryId = crypto.randomUUID();
  }
  return {
    [queryId]: {
      name: null,
      sql: null,
      lineage: {}
    }
  };
}

function makeInitialState() {
  const newQueryId = crypto.randomUUID();
  return {
    queries: makeEmptyQuery(newQueryId),
    queryId: newQueryId,
  }
}

export const lineageSlice = createSlice({
  name: "lineage",
  initialState: makeInitialState(),
  reducers: {
    // Устанавливаем SQL
    setSql: (state, action) => {
      state.queries[action.payload.queryId].sql = action.payload.sql;
    },
    // Устанавливаем текущие запрос, с которым работает пользователь по queryId
    setQueryId: (state, action) => {
      state.queryId = action.payload;
    },
    // Добавляем новый пустой запрос
    addNewEmptyQuery: (state) => {
      const newEmptyQuery = makeEmptyQuery();
      state.queries = {...state.queries, ...newEmptyQuery};
      state.queryId = Object.keys(newEmptyQuery)[0];
    },
    // Удаляем запрос по queryId
    deleteQueryByQueryId: (state, action) => {
      if (Object.keys(state.queries).length > 1) {
        delete state.queries[action.payload];
      }
      else {
        state.queries[action.payload] = makeEmptyQuery();
      }
      if (state.queryId === action.payload) {
        state.queryId = Object.keys(state.queries)[0];
      }
    }
  },
  extraReducers: (builder) => {
    builder
      // Построение Lineage
      // .addCase(makeLineage.pending, (state) => {
      //   state.sql = null;
      //   state.query_id = null;
      // })
      // .addCase(makeLineage.rejected, (state) => {
      //   state.sql = null;
      //   state.query_id = null;
      // })
      .addCase(makeLineage.fulfilled, (state, action) => {
        state.queries[action.payload.queryId].lineage = action.payload.lineage;
      })
  },
});
export const {
  setSql,
  setQueryId,
  addNewEmptyQuery,
  deleteQueryByQueryId
} = lineageSlice.actions;

// Selectors
export const selectQueries = (state) => state.lineage.queries;
export const selectQueryId = (state) => state.lineage.queryId;

export default lineageSlice.reducer;