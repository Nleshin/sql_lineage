import { useSelector, useDispatch } from 'react-redux';
import { Box, Snackbar, Alert, AlertTitle, Typography } from '@mui/material';

import {
    resetAlert,
    selectStatusAlert,
    selectMessageAlert,
    status
} from '../../redux/alertReducer';

export default function Content({ children }) {

    const dispatch = useDispatch();

    const alertStatus = useSelector(selectStatusAlert);
    const alertMessage = useSelector(selectMessageAlert);

    return (
        <>
            <Box
                sx={{
                    display: "grid",
                    gridTemplateAreas: "content",
                    gridTemplateRows: "100%",
                    gridTemplateColumns: "100%",
                    minHeight: "100%",
                    height: "0",
                    gridArea: "content",
                    boxSizing: "border-box"
                }}
            >
                {children}
            </Box>
            {alertStatus &&
                <Snackbar
                    open={alertStatus}
                    autoHideDuration={1000000000}
                >
                    <Alert
                        severity={alertStatus === status.SUCCESS ? status.SUCCESS : status.ERROR}
                        variant="filled"
                        onClose={() => dispatch(resetAlert())}
                    >
                        <AlertTitle>{alertMessage}</AlertTitle>
                    </Alert>
                </Snackbar>
            }
        </>
    );
};