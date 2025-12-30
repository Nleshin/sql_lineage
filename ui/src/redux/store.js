import { configureStore } from '@reduxjs/toolkit';
import lineageReducer from './lineageReducer';
import alertReducer from './alertReducer';

export default configureStore({
  reducer: {
    alert: alertReducer,
    lineage: lineageReducer
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: false,
    }),
});