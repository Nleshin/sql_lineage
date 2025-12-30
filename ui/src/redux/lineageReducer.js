import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import * as lineageApi from "../api/lineageApi";

// Построение Lineage
export const makeLineage = createAsyncThunk(
  "params/makeLineage",
  async (sql) => {
    const response = await lineageApi.parse(sql);
    return response;
  }
);

function makeEmptyQuery() {
  return {
    name: null,
    sql: null,
    lineage: null,
  };
}

export const lineageSlice = createSlice({
  name: "lineage",
  initialState: {
    queries: {
      [crypto.randomUUID()]: makeEmptyQuery(),
    }
  },
  reducers: {
    setSql: (state, action) => {
      state.sql = action.payload;
    },
    addNewEmptyQuery: (state) => {
      state.queries[crypto.randomUUID()] = makeEmptyQuery();
    },
    deleteQueryByQueryId: (state, action) => {
      if (Object.keys(state.queries).length > 1) {
        delete state.queries[action.payload];
      }
      else {
        state.queries[action.payload] = makeEmptyQuery();
      }
    }
},
  extraReducers: (builder) => {
    builder
      // Построение Lineage
      .addCase(makeLineage.pending, (state) => {
        state.sql = null;
        state.query_id = null;
      })
      .addCase(makeLineage.rejected, (state) => {
        state.sql = null;
        state.query_id = null;
      })
      .addCase(makeLineage.fulfilled, (state, action) => {
        state.sql = null;
        state.query_id = null;
      })
  },
});
export const {
  setSql,
  addNewEmptyQuery,
  deleteQueryByQueryId
} = lineageSlice.actions;

// Selectors
export const selectQueries = (state) => state.lineage.queries;

export default lineageSlice.reducer;