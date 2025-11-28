import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import { Link as RouterLink } from "react-router-dom";

export default function Hero() {
  return (
    <Box sx={{ py: 8, bgcolor: "background.default" }}>
      <Container maxWidth="md" sx={{ textAlign: "center" }}>
        <Typography variant="h3" gutterBottom>
          AutoDataLab
        </Typography>
        <Typography variant="h6" color="text.secondary" paragraph>
          Upload a dataset and automatically get cleaning, EDA, visualizations
          and ML model reports. Perfect for prototyping, learning, or improving
          data quality.
        </Typography>
        <Button
          variant="contained"
          size="large"
          component={RouterLink}
          to="/upload"
        >
          Get started — Upload dataset
        </Button>
      </Container>
    </Box>
  );
}
