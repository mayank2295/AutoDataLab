import Container from "@mui/material/Container";
import Grid from "@mui/material/Grid";
import FeatureCard from "../../components/FeatureCards";
import Hero from "../../components/Hero";

export default function Home() {
  return (
    <>
      <Hero />
      <Container sx={{ py: 4 }}>
        <Grid container spacing={3}>
          <Grid item xs={12} sm={6} md={4}>
            <FeatureCard
              title="Automated Cleaning"
              body="Missing values, type inference, duplicate detection and basic imputation."
            />
          </Grid>
          <Grid item xs={12} sm={6} md={4}>
            <FeatureCard
              title="Exploratory Data Analysis"
              body="Summary stats, distributions, correlation insights and visualization-ready data."
            />
          </Grid>
          <Grid item xs={12} sm={6} md={4}>
            <FeatureCard
              title="Baseline ML Models"
              body="Train baseline models for regression/classification and get performance metrics."
            />
          </Grid>
        </Grid>
      </Container>
    </>
  );
}
