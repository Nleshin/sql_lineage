import { Tooltip, tooltipClasses, TooltipProps } from "@mui/material";
import { styled } from '@mui/material/styles';
import * as React from 'react';

// Исправляем тип: children должен быть ReactElement, title — ReactNode
export interface HtmlTooltipProps extends Omit<TooltipProps, 'title'> {
  title: React.ReactNode; // title может быть JSX, строкой и т.д.
  children: React.ReactElement; // Только один React-элемент (например, кнопка, иконка)
}

const HtmlTooltip = styled(({ className, ...props }: HtmlTooltipProps) => (
  <Tooltip {...props} classes={{ popper: className }} />
))(({ theme }) => ({
  [`& .${tooltipClasses.tooltip}`]: {
    backgroundColor: "#f5f5f9",
        color: "rgba(0, 0, 0, 0.87)",
        maxWidth: "300em",
        maxHeight: "30em",
        overflow: "auto",
        fontSize: theme.typography.pxToRem(12),
        border: "1px solid #dadde9",
  },
}));

export default HtmlTooltip;
