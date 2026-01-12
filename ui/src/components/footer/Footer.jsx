import { Box } from '@mui/material';

function Footer() {
    return (
        <Box
            sx={{
                gridArea: "footer",
                backgroundColor: "rgb(55 55 55)",
                bottom: "0",
                width: "100%",
                height: "2em",
                fontSize: "15px",
                fontWeight: "bold",
                fontFamily: "sans-serif",
                color: "#e5e5e5",
                textAlign: "center",
                // paddingTop: "0.5%",
                // paddingBottom: "0.5%"
            }}
        >
        </Box >
    );
}

export default Footer;