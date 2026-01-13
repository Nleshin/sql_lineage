
import { useDispatch } from 'react-redux';
import { IconButton } from '@mui/material';
import {
    ContentCopy,
    ContentPaste,
    ContentCut,
    Save,
    SaveAs
} from '@mui/icons-material';
import { Box } from '@mui/material';
import { setAlert, status } from '../../../../../redux/alertReducer';

export default function HelperButtons({ editor }) {

    const dispatch = useDispatch();

    const helperButtons = [
        [
            {
                title: 'Сохранить всё',
                actionDescription: "Сохранить все SQL запросы",
                icon: <Save />,
                command: null,
            },
            {
                title: 'Сохранить выбранный SQL запрос и указать наименование',
                actionDescription: "Сохранить выбранный SQL запрос и указать наименование",
                icon: <SaveAs />,
                command: null,
            }
        ],
        [
            {
                title: 'Копировать',
                actionDescription: "SQL запрос скопирован",
                icon: <ContentCopy />,
                command: "editor.action.clipboardCopyAction",
            },
            {
                title: 'Вставить',
                actionDescription: "SQL запрос встален",
                icon: <ContentPaste />,
                command: "editor.action.clipboardPasteAction",
            },
            {
                title: 'Вырезать',
                actionDescription: "SQL запрос вырезан",
                icon: <ContentCut />,
                command: "editor.action.clipboardCutAction",
            }
        ]
    ]

    function editorHelperButtons(message, command) {
        // try {
        //     editor.trigger('source', command);
        //     dispatch(setAlert({ status: status.SUCCESS, message }));
        // }
        // catch {
        //     dispatch(setAlert({ status: status.ERROR, message: "Не удалось выполнить команду" }));
        // }
    }

    return (
        <Box
            sx={{
                display: "flex",
                justifyContent: "flex-end"
            }}>
            {
                helperButtons.map((buttonsGroup, index) =>
                    <Box
                        key={`buttonsGroup_${index}`}
                        sx={{
                            boxSizing: "border-box",
                            gridArea: "buttons",
                            display: "flex",
                            justifyContent: "flex-end",
                            borderLeft: "1px solid rgb(93, 93, 93, 0.18)",
                            padding: "0 0.5em"
                        }}
                    >
                        {buttonsGroup.map(button =>
                            <IconButton
                                key={button.title}
                                size="small"
                                title={button.title}
                                onClick={() => editorHelperButtons(button.actionDescription, button.command)}
                            >
                                {button.icon}
                            </IconButton>
                        )}
                    </Box>
                )
            }
        </Box>

    )
}