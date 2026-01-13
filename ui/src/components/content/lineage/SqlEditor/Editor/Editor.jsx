import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Box } from '@mui/material';
import { Editor as MonacoEditor, useMonaco } from '@monaco-editor/react';
import HelperButtons from './HelperButtons';
import { setSql } from '../../../../../redux/lineageReducer';


export default function Editor({sql, queryId}) {

    const dispatch = useDispatch();

    const [editor, setEditor] = useState(null);

    // const sql = useSelector(selectSql);

    // Обработчик изменения кода
    function handleEditorChange(value) {
        dispatch(setSql({sql: value, queryId}));
    }

    // Опции редактора
    const editorOptions = {
        minimap: { enabled: false },
        wordWrap: 'on',
        automaticLayout: true,
        scrollBeyondLastLine: false,
        fontSize: 15,
        fontWeight: 'bold',
        suggestOnTriggerCharacters: true,
        padding: {top: 5}
    };

    return (
        <Box sx={{
            minHeight: 0,
            height: "100%",
            gridArea: "sql_editor",
            backgroundColor: "white",
            boxSizing: "border-box",
            display: "grid",
            gridTemplateAreas: `
                      'buttons'
                      'editor'
                    `,
            gridTemplateRows: "max-content auto",
            gridTemplateColumns: "100%",
        }}>
            <HelperButtons editor={editor}/>
            <Box
                sx={{
                    gridArea: "editor",
                    minHeight: 0,
                    height: "100%",
                }}
            >
                <MonacoEditor
                    height="100%"
                    width="100%"
                    language="sql"
                    theme="vs-light"
                    value={sql}
                    options={editorOptions}
                    onChange={handleEditorChange}
                    onMount={(editor, monaco) => {
                        // Дополнительная кастомизация при монтировании
                        setEditor(editor);
                        console.log('Monaco Editor mounted', editor);
                    }}
                />
            </Box>
        </Box>
    )
}