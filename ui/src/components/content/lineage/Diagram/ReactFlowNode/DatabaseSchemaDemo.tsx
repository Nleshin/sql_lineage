import { memo } from "react";
import { Position } from "@xyflow/react";
import { LabeledHandle } from "@/components/labeled-handle";
import {
  DatabaseSchemaNode,
  DatabaseSchemaNodeHeader,
  DatabaseSchemaNodeBody,
  DatabaseSchemaTableRow,
  DatabaseSchemaTableCell,
  DatabaseSchemaObjectType
} from "@/components/database-schema-node";
import HtmlTooltipSQL from "@/components/custom/HtmlTooltipSQL";
import { UUID } from "node:crypto";

export type DatabaseSchemaNodeData = {
  data: {
    label: string;
    type: DatabaseSchemaObjectType;
    rawText: string | null;
    schema: { id: UUID, title: string; type: string | null; expression: string | null }[];
    onColumnClick?: (column: { id: UUID; title: string; expression: string | null }) => void;
  };
};

const DatabaseSchemaDemo = memo(({ data }: DatabaseSchemaNodeData) => {
  return (
    <DatabaseSchemaNode className="p-0">
      <DatabaseSchemaNodeHeader rawText={data.rawText} type={data.type}>{data.label}</DatabaseSchemaNodeHeader>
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
              {entry.expression && <HtmlTooltipSQL sql={entry.expression}/>}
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