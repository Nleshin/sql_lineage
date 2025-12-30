import { Separator as SeparatorResizePanel } from "react-resizable-panels";
// import { Box } from '@mui/material';

import styles from './Separator.module.css';

export default function Separator() {
    return (
        <SeparatorResizePanel className={styles.separator}>
            <svg viewBox="0 0 24 24">
                <path
                    fill="currentColor"
                    d="M18,16V13H15V22H13V2H15V11H18V8L22,12L18,16M2,12L6,16V13H9V22H11V2H9V11H6V8L2,12Z"
                />
            </svg>
        </SeparatorResizePanel >
    )
}