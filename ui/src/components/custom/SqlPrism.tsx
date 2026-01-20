import { Box, IconButton } from "@mui/material";
import { ContentCopy } from "@mui/icons-material";
import { Prism } from 'react-syntax-highlighter';

export default function SqlPrism({ sql, minWidth, customStyle }: { sql: string, minWidth: string | undefined, customStyle: {} }) {
    return (
        <Box
            sx={{
                overflow: "auto",
                backgroundColor: "rgb(245, 242, 240)",
                borderRadius: "0.5em",
                minWidth: minWidth || "max-content",
                maxWidth: "max-content"
            }}>
            <Box sx={{ textAlign: "right", paddingRight: "0.5em" }}>
                <IconButton
                    sx={{ p: 0 }}
                    aria-label="Копировать"
                    size="small"
                    title="Копировать"
                >
                    <ContentCopy sx={{ fontSize: "0.8em" }} />
                </IconButton>
            </Box>
            <Box sx={{ fontWeight: "bold" }}>
                <Prism
                    language="sql"
                    wrapLines
                    wrapLongLines
                    customStyle={{
                        paddingTop: 0,
                        ...customStyle
                    }}
                >
                    {sql}
                </Prism>
            </Box>
        </Box>
    );
};