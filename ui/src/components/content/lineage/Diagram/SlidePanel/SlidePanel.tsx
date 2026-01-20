import { useState } from "react";
import { Drawer, Box } from "@mui/material";
import { Edge } from "@xyflow/react";
import { ChevronsUpDown } from "lucide-react"
import SqlPrism from "@/components/custom/SqlPrism"
import { Button } from "@/components/ui/button";
import {
    Collapsible,
    CollapsibleContent,
    CollapsibleTrigger,
} from "@/components/ui/collapsible";
import {
    Table,
    TableBody,
    TableCaption,
    TableCell,
    TableFooter,
    TableHead,
    TableHeader,
    TableRow,
} from "@/components/ui/table";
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
        <Box
            sx={{
                top: "3em",
                padding: "1em 2em 1em 2em",
                height: "100%",
                overflow: "auto",
            }}
        >
            {selectedEdge
                ? <Box>
                    Информация о связи
                </Box>
                : selectedNodes &&
                <Box
                    sx={{ width: "100%" }}
                >

                    <h4 className="scroll-m-20 border-b text-xl font-semibold tracking-tight">
                        {selectedNodes[0]?.data.label}
                    </h4>

                    <Collapsible
                        className="flex w-[350px] flex-col gap-2 w-full border-1 mt-4 rounded-lg"
                    >
                        <div className="flex items-center justify-between gap-4">
                            <h4 className="text-sm font-semibold p-1">
                                Колонки
                            </h4>
                            <CollapsibleTrigger asChild>
                                <Button variant="ghost" size="icon" className="size-8 cursor-pointer">
                                    <ChevronsUpDown />
                                    <span className="sr-only">Toggle</span>
                                </Button>
                            </CollapsibleTrigger>
                        </div>
                        <CollapsibleContent className="flex flex-col gap-2">
                            <Table className="border-collapse border-spacing-0 table-auto w-full">
                                <TableHeader>
                                    <TableRow>
                                        <TableHead className="w-1 border-b border-r border-gray-200 bg-gray-50 text-gray-700 px-4 py-2 text-left text-xs font-semibold uppercase tracking-wider rounded-tl-lg">
                                            Наименование
                                        </TableHead>
                                        <TableHead className="border-b border-gray-200 bg-gray-50 text-gray-700 px-4 py-2 text-left text-xs font-semibold uppercase tracking-wider rounded-tr-lg">
                                            Информация
                                        </TableHead>
                                    </TableRow>
                                </TableHeader>
                                <TableBody>
                                    {selectedNodes[0]?.data.schema.map(column => (
                                        <TableRow
                                            key={column.title}
                                            className={"border-b border-[#cecece] border-solid"}
                                        >
                                            <TableCell className="w-1 border-r border-gray-200 px-4 py-2 font-medium text-sm rounded-l-lg bg-white">
                                                {column.title}
                                            </TableCell>
                                            <TableCell className="px-4 py-2 text-sm bg-white rounded-r-lg">
                                                {selectedNodes[0].targetEdges[column.id] &&
                                                    <Collapsible
                                                        className="flex flex-col gap-2 border-1 rounded-lg w-full"
                                                    >
                                                        <div className="flex items-center justify-between gap-4">
                                                            <h4 className="text-sm font-semibold p-1">
                                                                Входящие связи
                                                            </h4>
                                                            <CollapsibleTrigger asChild>
                                                                <Button variant="ghost" size="icon" className="size-8 cursor-pointer">
                                                                    <ChevronsUpDown />
                                                                    <span className="sr-only">Toggle</span>
                                                                </Button>
                                                            </CollapsibleTrigger>
                                                        </div>
                                                        <CollapsibleContent className="flex flex-col gap-2">
                                                            <Table className="border-collapse border-spacing-0 table-auto w-full">
                                                                <TableHeader>
                                                                    <TableRow>
                                                                        <TableHead className="w-1 border-b border-r border-gray-200 bg-gray-50 text-gray-700 px-4 py-2 text-left text-xs font-semibold uppercase tracking-wider rounded-tl-lg">
                                                                            Блок
                                                                        </TableHead>
                                                                        <TableHead className="border-b border-gray-200 bg-gray-50 text-gray-700 px-4 py-2 text-left text-xs font-semibold uppercase tracking-wider rounded-tr-lg">
                                                                            Колонки
                                                                        </TableHead>
                                                                    </TableRow>
                                                                </TableHeader>
                                                                <TableBody>
                                                                    {selectedNodes[0].targetEdges[column.id].map(targetEdges => { debugger })}
                                                                    <TableRow
                                                                        key={""}
                                                                        className={"border-b border-[#cecece] border-solid"}
                                                                    >
                                                                        <TableCell className="w-1 border-r border-gray-200 px-4 py-2 font-medium text-sm rounded-l-lg bg-white">
                                                                            Тест
                                                                        </TableCell>
                                                                        <TableCell className="w-1 border-r border-gray-200 px-4 py-2 font-medium text-sm rounded-l-lg bg-white">
                                                                            Тест
                                                                        </TableCell>
                                                                    </TableRow>
                                                                </TableBody>
                                                            </Table>
                                                        </CollapsibleContent>
                                                    </Collapsible>
                                                }
                                                <Collapsible
                                                    className="flex flex-col gap-2 border-1 rounded-lg w-full mt-2"
                                                >
                                                    <div className="flex items-center justify-between gap-4">
                                                        <h4 className="text-sm font-semibold p-1">
                                                            Исходящие связи
                                                        </h4>
                                                        <CollapsibleTrigger asChild>
                                                            <Button variant="ghost" size="icon" className="size-8 cursor-pointer">
                                                                <ChevronsUpDown />
                                                                <span className="sr-only">Toggle</span>
                                                            </Button>
                                                        </CollapsibleTrigger>
                                                    </div>
                                                    <CollapsibleContent className="flex flex-col gap-2">
                                                        <Table className="border-collapse border-spacing-0 table-auto w-full">
                                                            <TableHeader>
                                                                <TableRow>
                                                                    <TableHead className="w-1 border-b border-r border-gray-200 bg-gray-50 text-gray-700 px-4 py-2 text-left text-xs font-semibold uppercase tracking-wider rounded-tl-lg">
                                                                        Блок
                                                                    </TableHead>
                                                                    <TableHead className="border-b border-gray-200 bg-gray-50 text-gray-700 px-4 py-2 text-left text-xs font-semibold uppercase tracking-wider rounded-tr-lg">
                                                                        Колонки
                                                                    </TableHead>
                                                                </TableRow>
                                                            </TableHeader>
                                                            <TableBody>
                                                                <TableRow
                                                                    key={""}
                                                                    className={"border-b border-[#cecece] border-solid"}
                                                                >
                                                                    <TableCell className="w-1 border-r border-gray-200 px-4 py-2 font-medium text-sm rounded-l-lg bg-white">
                                                                        Тест
                                                                    </TableCell>
                                                                    <TableCell className="w-1 border-r border-gray-200 px-4 py-2 font-medium text-sm rounded-l-lg bg-white">
                                                                        Тест
                                                                    </TableCell>
                                                                </TableRow>
                                                            </TableBody>
                                                        </Table>
                                                    </CollapsibleContent>
                                                </Collapsible>
                                                {column.expression && (
                                                    <Collapsible
                                                        className="flex flex-col gap-2 border-1 rounded-lg w-full mt-2"
                                                    >
                                                        <div className="flex items-center justify-between gap-4">
                                                            <h4 className="text-sm font-semibold p-1">
                                                                SQL
                                                            </h4>
                                                            <CollapsibleTrigger asChild>
                                                                <Button variant="ghost" size="icon" className="size-8 cursor-pointer">
                                                                    <ChevronsUpDown />
                                                                    <span className="sr-only">Toggle</span>
                                                                </Button>
                                                            </CollapsibleTrigger>
                                                        </div>
                                                        <CollapsibleContent className="flex flex-col gap-2">
                                                            <SqlPrism
                                                                sql={column.expression}
                                                                customStyle={{
                                                                    margin: 0,
                                                                    fontWeight: "bold"
                                                                }}
                                                                minWidth="100%"
                                                            />
                                                        </CollapsibleContent>
                                                    </Collapsible>
                                                )}
                                            </TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </CollapsibleContent>
                    </Collapsible>

                    {selectedNodes[0]?.data.rawText &&
                        <Collapsible
                            className="flex flex-col gap-2 w-full border-1 mt-4 rounded-lg"
                        >
                            <div className="flex items-center justify-between gap-4">
                                <h4 className="text-sm font-semibold p-1">
                                    SQL
                                </h4>
                                <CollapsibleTrigger asChild>
                                    <Button variant="ghost" size="icon" className="size-8 cursor-pointer">
                                        <ChevronsUpDown />
                                        <span className="sr-only">Toggle</span>
                                    </Button>
                                </CollapsibleTrigger>
                            </div>
                            <CollapsibleContent className="flex flex-col gap-2">
                                <SqlPrism
                                    sql={selectedNodes[0]?.data.rawText}
                                    customStyle={{
                                        margin: 0,
                                        fontWeight: "bold"
                                    }}
                                    minWidth="100%"
                                />
                            </CollapsibleContent>
                        </Collapsible>
                    }
                </Box>
            }
        </Box>
    );
};