import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";

// Thunk Creators
// export const getParamsByUserboxName = createAsyncThunk(
//   "params/getParamsByUserboxName",
//   async (userboxName) => {
//     const responseParams = await paramsApi.getParamsByUserboxName(
//       userboxName,
//       false
//     );
//     return responseParams.data;
//   }

export const status = {
    SUCCESS: "success",
    ERROR: "error",
    WARNING: "warning",
}

export const alertSlice = createSlice({
  name: "alert",
  initialState: {
    status: null,
    message: null
  },
  reducers: {
    setAlert: (state, action) => {
      state.status = action.payload.status;
      state.message = action.payload.message;
    },
    resetAlert: (state) => {
      state.status = null;
      state.message = null;
    }
  }
});
export const { setAlert, resetAlert } = alertSlice.actions;

// Selectors
export const selectStatusAlert = (state) => state.alert.status;
export const selectMessageAlert = (state) => state.alert.message;

export default alertSlice.reducer;