import { useEffect } from "react";
import {
  Background,
  Edge,
  ReactFlow,
  Controls,
  MiniMap,
  Node,
  useNodesState,
  useEdgesState
} from "@xyflow/react";
import DatabaseSchemaDemo from "./ReactFlowNode/DatabaseSchemaDemo";
import { UUID } from "node:crypto";

// --- Типы данных из lineage ---
export type ColumnInfo = {
  column_id: UUID;
  column_name: string;
  // Дополнительные поля при необходимости: type, nullable и т.д.
};

export type GeneralInfo = {
  id: UUID;
  name: string;
  owner?: string;
  type: string; // например: 'table', 'view' и т.д.
  columns: Record<string, ColumnInfo>;
};

export type LineageNodeData = {
  general_info: GeneralInfo;
  links: {}
  // Другие поля при необходимости: dependencies, metadata и т.д.
};

export type LineageData = Record<string, LineageNodeData>;

// --- Узлы React Flow ---
export type CustomNodeData = {
  label: string;
  type: string;
  schema: {
    id: string;
    title: string;
    type: string | null
  }[];
};

export type CustomNode = Node<CustomNodeData>;

// --- Пропсы компонента ---
type DiagramProps = {
  lineage: LineageData;
};

const nodeTypes = {
  databaseSchema: DatabaseSchemaDemo,
};

function makeNodes(lineage: LineageData): CustomNode[] {
  const nodes: CustomNode[] = [];

  for (const [id, info] of Object.entries(lineage)) {

    // Формируем массив колонок для узла
    const columns = Object.values(info.general_info.columns).map((column_info: ColumnInfo) => ({
      id: column_info.column_id,
      title: column_info.column_name,
      type: null
    }));

    // Формируем label для узла
    const nodeOwner = info.general_info.owner ? info.general_info.owner + "." : "";
    const nodeName = info.general_info.name || "";
    const nodeType = info.general_info.type;
    let nodeLabel = nodeType;
    if (nodeName) {
      nodeLabel = `${nodeOwner}${nodeName} - ${nodeType}`;
    }

    // Создаем узел
    nodes.push({
      id,
      position: { x: 0, y: 0 },
      type: "databaseSchema",
      data: {
        label: nodeLabel,
        type: nodeType,
        schema: columns,
      },
    });
  }
  return nodes;
}

function makeUnionEdges(blockInfo, unionInfo): Edge[] {

  const edges: Edge[] = [];

  Object.values(blockInfo.columns).map((blockColumn, index) => {
    const unionColumn = unionInfo.columns[index];
    if (unionColumn) {
      edges.push({
        id: `${unionInfo.id}(${unionColumn.column_id}) - ${blockInfo.id}(${blockColumn.column_id})`,
        source: unionInfo.id,
        target: blockInfo.id,
        sourceHandle: unionColumn.column_id,
        targetHandle: blockColumn.column_id,
      })
    }
  })

  return edges;
}

function makeEdges(lineage: LineageData): Edge[] {

  const edges: Edge[] = [];

  for (const [id, info] of Object.entries(lineage)) {

    // Обработка связей если блок состоит из UNION
    if (info.general_info.unions) {
      for (const unionId of info.general_info.unions) {
        edges.push(...makeUnionEdges(info.general_info, lineage[unionId].general_info));
      }
    }
  }
  return edges
}

export default function Diagram({ lineage }: DiagramProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState<CustomNode>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);

  useEffect(() => {
    setNodes(makeNodes(lineage));
    setEdges(makeEdges(lineage));
  }, [lineage]);

  return (
    <ReactFlow
      nodes={nodes}
      onNodesChange={onNodesChange}
      edges={edges}
      onEdgesChange={onEdgesChange}
      nodeTypes={nodeTypes}
      fitView
    >
      <Background />
      <Controls />
      <MiniMap />
    </ReactFlow>
  );
}
