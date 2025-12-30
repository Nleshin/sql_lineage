import { Route, createBrowserRouter, createRoutesFromElements, RouterProvider } from "react-router-dom";

import Header from "./app_components/header/Header";
import Content from "./app_components/content/Content";
import Footer from "./app_components/footer/Footer";

import Home from "./app_components/content/home/Home";
import Lineage from "./app_components/content/lineage/Lineage";
import Profile from "./app_components/content/profile/Profile";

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
