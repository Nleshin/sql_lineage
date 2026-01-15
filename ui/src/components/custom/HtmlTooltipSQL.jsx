import { Box, IconButton } from "@mui/material";
import { Code, ContentCopy } from "@mui/icons-material";
import { Prism } from 'react-syntax-highlighter';
import HtmlTooltip from "@/components/custom/HtmlTooltip";

export default function HtmlTooltipSQL({sql}) {
    return (
        <HtmlTooltip
            title={
                <Box sx={{ display: "grid", width: "max-content", overflow: "hidden" }}>
                    <Box sx={{ textAlign: "right" }}>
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
                                marginTop: "0",
                            }}
                        >
                            {sql}
                        </Prism>
                    </Box>
                </Box>
            }
        >
            <IconButton
                sx={{ p: 0 }}
                aria-label="Посмотреть код"
            >
                <Code />
            </IconButton>
        </HtmlTooltip>
    )
}