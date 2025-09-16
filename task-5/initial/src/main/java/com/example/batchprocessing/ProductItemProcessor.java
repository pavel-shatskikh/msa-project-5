package com.example.batchprocessing;

import jakarta.annotation.Nullable;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.item.ItemProcessor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Component;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Map;

@Component
public class ProductItemProcessor implements ItemProcessor<Product, Product> {

    private static final Logger log = LoggerFactory.getLogger(ProductItemProcessor.class);

    @Autowired
    private NamedParameterJdbcTemplate jdbcTemplate;

    @Override
    public Product process(final Product product) {
        final String loyalityData = getLoyalityDataByProductSku(product.productSku());
        final Product result = new Product(
                product.productId(),
                product.productSku(),
                product.productName(),
                product.productAmount(),
                loyalityData == null ? product.productData() : loyalityData);

        log.info("Process product from {} to {}", product, result);

        return result;
    }

    @Nullable
    private String getLoyalityDataByProductSku(final Long productSku) {
        final List<Loyality> items = jdbcTemplate.query("select * from loyality_data where productSku = :productSku",
                Map.of("productSku", productSku),
                LoyalityDataRowMapper.INSTANCE);
        if (items.isEmpty()) {
            return null;
        } else {
            return items.getFirst().loyalityData();
        }
    }

    private static class LoyalityDataRowMapper implements RowMapper<Loyality> {

        private static final LoyalityDataRowMapper INSTANCE = new LoyalityDataRowMapper();

        @Override
        public Loyality mapRow(ResultSet rs, int rowNum) throws SQLException {
            return new Loyality(rs.getLong("productSku"), rs.getString("loyalityData"));
        }
    }
}
