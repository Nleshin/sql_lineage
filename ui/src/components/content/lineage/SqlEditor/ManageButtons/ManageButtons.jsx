import { useDispatch, useSelector } from 'react-redux';
import { Box, Button } from '@mui/material';
// import { selectSql, makeLineage } from '../../../../../redux/lineageReducer';
// import { setAlert, status } from '../../../../../redux/alertReducer';

export default function ManageButtons() {

    const dispatch = useDispatch();

    function handlerBuildLineage() {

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