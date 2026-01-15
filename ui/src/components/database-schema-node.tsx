import React, { type ReactNode } from "react";
import { Box } from "@mui/material";
import {
  BaseNode,
  BaseNodeContent,
  BaseNodeHeader,
} from "@/components/base-node";
import { TableBody, TableRow, TableCell } from "@/components/ui/table";
import HtmlTooltipSQL from "@/components/custom/HtmlTooltipSQL";

/* DATABASE SCHEMA NODE HEADER ------------------------------------------------ */
/**
 * A container for the database schema node header.
 */
export type DatabaseSchemaObjectType = 'TABLE' | 'CTE' | 'SUBQUERY' | 'UNION' | 'function';

export type DatabaseSchemaNodeHeaderProps = {
  children?: ReactNode;
  type?: DatabaseSchemaObjectType;
  rawText?: string | null;
};

export const DatabaseSchemaNodeHeader = ({
  children,
  type,
  rawText,
}: DatabaseSchemaNodeHeaderProps) => {

  const bgColor = () => {
    switch (type) {
      case 'TABLE':
        return 'bg-green-500/50';
      case 'CTE':
        return 'bg-blue-500/50';
      case 'SUBQUERY':
        return 'bg-purple-500/50';
      case 'UNION':
        return 'bg-orange-500/50';
      default:
        return 'bg-sky-500/50';
    }
  };

  return (
    <BaseNodeHeader className={`rounded-tl-md rounded-tr-md ${bgColor()} p-2 text-center text-sm text-muted-foreground flex items-center`}>
      <Box>{children}</Box>
      {rawText &&
        <Box>
          <HtmlTooltipSQL sql={rawText} />
        </Box>
      }
    </BaseNodeHeader>
  );
};

/* DATABASE SCHEMA NODE BODY -------------------------------------------------- */
/**
 * A container for the database schema node body that wraps the table.
 */
export type DatabaseSchemaNodeBodyProps = {
  children?: ReactNode;
};

export const DatabaseSchemaNodeBody = ({
  children,
}: DatabaseSchemaNodeBodyProps) => {
  return (
    <BaseNodeContent className="p-0">
      <table className="border-spacing-10 overflow-visible">
        <TableBody>{children}</TableBody>
      </table>
    </BaseNodeContent>
  );
};

/* DATABASE SCHEMA TABLE ROW -------------------------------------------------- */
/**
 * A wrapper for individual table rows in the database schema node.
 */

export type DatabaseSchemaTableRowProps = {
  children: ReactNode;
  className?: string;
  onClick?: (e: React.MouseEvent) => void;
};

export const DatabaseSchemaTableRow = ({
  children,
  className,
  onClick,
}: DatabaseSchemaTableRowProps) => {
  return (
    <TableRow
      className={`relative text-xs ${className || ""}`}
      onClick={onClick}
    >
      {children}
    </TableRow>
  );
};

/* DATABASE SCHEMA TABLE CELL ------------------------------------------------- */
/**
 * A simplified table cell for the database schema node.
 * Renders static content without additional dynamic props.
 */
export type DatabaseSchemaTableCellProps = {
  className?: string;
  children?: ReactNode;
};

export const DatabaseSchemaTableCell = ({
  className,
  children,
}: DatabaseSchemaTableCellProps) => {
  return <TableCell className={className}>{children}</TableCell>;
};

/* DATABASE SCHEMA NODE ------------------------------------------------------- */
/**
 * The main DatabaseSchemaNode component that wraps the header and body.
 * It maps over the provided schema data to render rows and cells.
 */
export type DatabaseSchemaNodeProps = {
  className?: string;
  children?: ReactNode;
};

export const DatabaseSchemaNode = ({
  className,
  children,
}: DatabaseSchemaNodeProps) => {
  return <BaseNode className={className}>{children}</BaseNode>;
};
