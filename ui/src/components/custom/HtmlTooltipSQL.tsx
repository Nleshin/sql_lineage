import { Box, IconButton } from "@mui/material";
import { Code, ContentCopy } from "@mui/icons-material";
import HtmlTooltip from "@/components/custom/HtmlTooltip";
import SqlPrism from "./SqlPrism";

export default function HtmlTooltipSQL({ sql }: { sql: string }) {
    return (
        <HtmlTooltip
            title={
                <SqlPrism
                    sql={sql}
                    customStyle={{
                        marginTop: "0",
                    }}
                />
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