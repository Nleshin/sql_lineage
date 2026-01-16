import { Drawer, Box } from "@mui/material";
import { Edge } from "@xyflow/react";
import { CustomNode } from "../Diagram";

type SlidePanelProps = {
    isOpen: boolean;
    setOpen: (open: boolean) => void;
    selectedEdge: Edge | null;
    selectedNodes: CustomNode[] | null;
};

export default function SlidePanel({ isOpen, setOpen, selectedEdge, selectedNodes }: SlidePanelProps) {

    const handleClose = () => {
        setOpen(false);
    }

    return (
        <Drawer
            anchor={"right"}
            open={isOpen}
            onClose={handleClose}
            variant="persistent"
            transitionDuration={1000}
            slotProps={{paper: {style: {top: "3em", height: 'calc(100% - 5em)', padding: "1em 2em 1em 2em"}}}}
        >
            {selectedEdge
                ? <Box>
                    Информация о связи
                </Box>
                : <Box>
                    Информация о блоке
                </Box>
            }
        </Drawer>
    );
};