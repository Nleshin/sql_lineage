import { memo } from "react";
import { Position } from "@xyflow/react";
import { Box, IconButton } from "@mui/material";
import { Code, ContentCopy } from "@mui/icons-material";
import { Prism } from 'react-syntax-highlighter';
import { LabeledHandle } from "@/components/labeled-handle";
import {
  DatabaseSchemaNode,
  DatabaseSchemaNodeHeader,
  DatabaseSchemaNodeBody,
  DatabaseSchemaTableRow,
  DatabaseSchemaTableCell,
  DatabaseSchemaObjectType
} from "@/components/database-schema-node";
import HtmlTooltip from "@/components/custom/HtmlTooltip";
import { UUID } from "node:crypto";

export type DatabaseSchemaNodeData = {
  data: {
    label: string;
    type: DatabaseSchemaObjectType;
    schema: { id: UUID, title: string; type: string | null; expression: string | null }[];
    onColumnClick?: (column: { id: UUID; title: string; expression: string | null }) => void;
  };
};

const DatabaseSchemaDemo = memo(({ data }: DatabaseSchemaNodeData) => {
  return (
    <DatabaseSchemaNode className="p-0">
      <DatabaseSchemaNodeHeader type={data.type}>{data.label}</DatabaseSchemaNodeHeader>
      <DatabaseSchemaNodeBody>
        {data.schema.map((entry) => (
          <DatabaseSchemaTableRow
            key={entry.id}
            className="cursor-pointer hover:bg-blue-100"
            onClick={(e) => {
              e.stopPropagation(); // ← важно: не срабатывать как клик на панель
              data.onColumnClick?.({
                id: entry.id,
                title: entry.title,
                expression: entry.expression,
              });
            }}
          >
            <DatabaseSchemaTableCell className="pl-0 pr-6 font-light flex">
              <LabeledHandle
                id={entry.id}
                title={entry.title}
                type="target"
                position={Position.Left}
              />
              {entry.expression &&
                <HtmlTooltip
                  title={
                    <Box sx={{ display: "grid", width: "max-content" }}>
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
                          {entry.expression}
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
              }

            </DatabaseSchemaTableCell>
            <DatabaseSchemaTableCell className="pr-0 font-thin">
              <LabeledHandle
                id={entry.id}
                title={""}
                type="source"
                position={Position.Right}
                className="p-0"
                handleClassName="p-0"
                labelClassName="p-0 w-full pr-3 text-right"
              />
            </DatabaseSchemaTableCell>
          </DatabaseSchemaTableRow>
        ))}
      </DatabaseSchemaNodeBody>
    </DatabaseSchemaNode >
  );
});

export default DatabaseSchemaDemo;