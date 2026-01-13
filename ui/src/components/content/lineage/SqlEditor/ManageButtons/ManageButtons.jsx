import { useDispatch, useSelector } from 'react-redux';
import { Box, Button } from '@mui/material';
import { makeLineage } from '../../../../../redux/lineageReducer';
// import { setAlert, status } from '../../../../../redux/alertReducer';

export default function ManageButtons({sql, queryId}) {

    const dispatch = useDispatch();

    function handlerBuildLineage() {
        dispatch(makeLineage({sql, queryId}));
    };

    const buttons = [
        {
            name: "Форматировать",
            title: "Привести SQL запрос к читаемому виду",
            clickHandler: () => { }
        },
        {
            name: "Построить Lineage",
            title: "Построить Lineage",
            clickHandler: handlerBuildLineage
        }
    ]

    return (
        <Box sx={{
            gridArea: "buttons",
            padding: "0.5em 0",
            display: "flex",
            justifyContent: "flex-end",
            boxSizing: "border-box",
            borderBottom: "1px solid rgb(93, 93, 93, 0.18)",
        }}>
            {buttons.map(button =>
                <Button
                    key={button.title}
                    size='small'
                    sx={{
                        fontWeight: 'bold',
                        borderRadius: "0.5em",
                        marginLeft: "0.5em"
                    }}
                    variant='contained'
                    title={button.title}
                    onClick={button.clickHandler}
                >
                    {button.name}
                </Button>
            )}
        </Box>
    )
};