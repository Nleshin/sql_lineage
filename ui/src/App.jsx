import { Route, createBrowserRouter, createRoutesFromElements, RouterProvider } from "react-router-dom";

import Header from "./components/header/Header";
import Content from "./components/content/Content";
import Footer from "./components/footer/Footer";

import Home from "./components/content/home/Home";
import Lineage from "./components/content/lineage/Lineage";
import Profile from "./components/content/profile/Profile";

import '@xyflow/react/dist/style.css';
import './App.css';
import styles from './AuthContent.module.css';

const AuthContent = ({ children }) => {

  return (
    <div className={styles.auth_content}>
      <Header />
      <Content>{children}</Content>
      <Footer />
    </div>
  )
};

function App() {
  const router = createBrowserRouter(
    createRoutesFromElements(
      <Route path="">
        <Route path="/" element={<AuthContent><Home /></AuthContent>} />
        <Route path="/profile" element={<AuthContent><Profile /></AuthContent>} />
        <Route path="/lineage" element={<AuthContent><Lineage /></AuthContent>} />
      </Route>
    )
  );
  
  return <RouterProvider router={router} />;
}

export default App;
