import { useEffect } from 'react';
import { useDispatch } from 'react-redux';
import {
  Box,
  Tab,
  Tabs,
  IconButton,
} from '@mui/material';
import { TabContext, TabPanel } from '@mui/lab';
import { Add, Close } from '@mui/icons-material';
import ManageButtons from './ManageButtons/ManageButtons';
import Editor from './Editor/Editor';
import {
  addNewEmptyQuery,
  deleteQueryByQueryId,
  setQueryId
} from '../../../../redux/lineageReducer';

export default function SqlEditor({ queries, queries_ids, queryId }) {

  const dispatch = useDispatch();

  const handleChangeTab = (_, newQueryId) => {
    dispatch(setQueryId(newQueryId));
  };

  return (
    <Box sx={{
      display: "grid",
      gridTemplateAreas: `
                        "tabs" 
                        "tab_content"`,
      gridTemplateRows: "max-content auto",
      gridTemplateColumns: "100%",
      minHeight: 0,
      height: "100%",
      backgroundColor: "#80808026",
      padding: "1em 0.5em 1em 0.5em;",
      boxSizing: "border-box",
    }}>

      <TabContext value={queryId}>
        {/* Переключение вкладок */}
        <Box
          sx={{
            display: "grid",
            alignContent: "center",
            alignItems: "center",
            gridTemplateColumns: "auto max-content",
            gridTemplateRows: "100%",
            gridTemplateAreas: `"tab new_tab_button"`,
            gridArea: "tabs",
          }}
        >
          <Box
            sx={{
              gridArea: "tab",
            }}>
            <Tabs
              value={queryId}
              onChange={handleChangeTab}
              aria-label="Вкладки SQL запросов"
              variant="scrollable"
              scrollButtons="auto"
              sx={{ minHeight: 0 }}
            >
              {queries_ids.map((query_id, pos) =>
                <Tab
                  key={query_id}
                  sx={{
                    fontWeight: "bold",
                    backgroundColor: "white",
                    borderTopRightRadius: "1em",
                    borderTopLeftRadius: "1em",
                    borderTop: "1px solid rgb(93, 93, 93, 0.18)",
                    borderRight: "1px solid rgb(93, 93, 93, 0.18)",
                    borderLeft: "1px solid rgb(93, 93, 93, 0.18)",
                    padding: "0 1em",
                    display: "flex",
                  }}
                  label={
                    <span>
                      {queries[query_id].name || `Вкладка ${pos + 1}`}
                      <IconButton
                        size="small"
                        component="span"
                        variant="contained"
                        onClick={(event) => {
                          event.stopPropagation();
                          dispatch(deleteQueryByQueryId(query_id));
                        }}
                        title="Удалить SQL запрос"
                      >
                        <Close color='error' />
                      </IconButton>
                    </span>
                  } value={query_id} />
              )}
            </Tabs>
          </Box>
          <Box
            sx={{
              gridArea: "new_tab_button",
            }}>
            <IconButton
              title="Добавить новый SQL запрос"
              onClick={() => dispatch(addNewEmptyQuery())}
            >
              <Add />
            </IconButton>
          </Box>
        </Box>

        {/* Содержимое выбранной вкладки */}
        <TabPanel
          sx={{
            display: "grid",
            gridTemplateAreas: `
                      'buttons'
                      'sql_editor'
                    `,
            gridTemplateRows: "max-content auto",
            gridTemplateColumns: "100%",
            minHeight: 0,
            height: "100%",
            backgroundColor: "white",
            padding: "0.2em 1em 0 0.3em",
            boxSizing: "border-box",
            borderTopRightRadius: "1em",
            border: "1px solid rgb(93, 93, 93, 0.18)",
            gridArea: "tab_content",
          }}
          value={queryId}
        >
          <ManageButtons sql={queries[queryId].sql} queryId={queryId}/>
          <Editor sql={queries[queryId].sql} queryId={queryId}/>
        </TabPanel>

      </TabContext >
    </Box >
  );
}
